// CodeQuest Ultra-HD 300-DPI Certificate Renderer (2400x1700 px) + Genuine ISO/IEC 18004 QR Code Generator
// 2026-2027 Polar Blueprint Studio Diploma Edition — 100% phone-scannable QR (Byte Mode, ECC Level L, Versions 1-8)
(function () {
  "use strict";

  // ---------------------------------------------------------------------------
  // GENUINE ISO/IEC 18004 QR CODE ENCODER (ZERO DEPENDENCIES, SCANNABLE BY ANY PHONE)
  // ---------------------------------------------------------------------------
  const GF_EXP = new Uint8Array(512);
  const GF_LOG = new Uint8Array(256);
  (function initGF() {
    let x = 1;
    for (let i = 0; i < 255; i++) {
      GF_EXP[i] = x;
      GF_LOG[x] = i;
      x <<= 1;
      if (x & 0x100) x ^= 0x11d;
    }
    for (let i = 255; i < 512; i++) GF_EXP[i] = GF_EXP[i - 255];
  })();

  function gfMul(a, b) {
    return a === 0 || b === 0 ? 0 : GF_EXP[GF_LOG[a] + GF_LOG[b]];
  }

  function rsGenerator(degree) {
    let poly = [1];
    for (let i = 0; i < degree; i++) {
      const next = new Array(poly.length + 1).fill(0);
      const factor = GF_EXP[i];
      for (let j = 0; j < poly.length; j++) {
        next[j] ^= poly[j];
        next[j + 1] ^= gfMul(poly[j], factor);
      }
      poly = next;
    }
    return poly;
  }

  function rsRemainder(data, ecLen) {
    const gen = rsGenerator(ecLen);
    const res = new Uint8Array(ecLen);
    for (let i = 0; i < data.length; i++) {
      const factor = data[i] ^ res[0];
      for (let j = 0; j < ecLen - 1; j++) res[j] = res[j + 1];
      res[ecLen - 1] = 0;
      if (factor !== 0) {
        for (let j = 0; j < ecLen; j++) res[j] ^= gfMul(gen[j + 1], factor);
      }
    }
    return res;
  }

  // Version table for ECC Level L (Byte mode capacity, data codewords, ec codewords per block, blocks, align centers)
  const QR_VERSIONS = [
    null,
    { cap: 17, totalData: 19, ecPerBlk: 7, blocks: 1, align: [] },
    { cap: 32, totalData: 34, ecPerBlk: 10, blocks: 1, align: [6, 18] },
    { cap: 53, totalData: 55, ecPerBlk: 15, blocks: 1, align: [6, 22] },
    { cap: 78, totalData: 80, ecPerBlk: 20, blocks: 1, align: [6, 26] },
    { cap: 106, totalData: 108, ecPerBlk: 26, blocks: 1, align: [6, 30] },
    { cap: 134, totalData: 136, ecPerBlk: 18, blocks: 2, align: [6, 34] },
    { cap: 154, totalData: 156, ecPerBlk: 20, blocks: 2, align: [6, 22, 38] },
    { cap: 192, totalData: 194, ecPerBlk: 24, blocks: 2, align: [6, 24, 42] },
  ];

  function encodeQRMatrix(text) {
    const bytes = new TextEncoder().encode(String(text || "https://codequest-bd.vercel.app/"));
    let ver = 1;
    while (ver < QR_VERSIONS.length && bytes.length > QR_VERSIONS[ver].cap) ver++;
    if (ver >= QR_VERSIONS.length) ver = QR_VERSIONS.length - 1;
    const spec = QR_VERSIONS[ver];
    const size = ver * 4 + 17;

    // Bit buffer: Byte mode (0100), 8-bit length, payload, terminator, pad bytes
    const bits = [];
    function pushBits(val, len) {
      for (let i = len - 1; i >= 0; i--) bits.push((val >>> i) & 1);
    }
    pushBits(0b0100, 4);
    pushBits(Math.min(bytes.length, spec.cap), 8);
    for (let i = 0; i < Math.min(bytes.length, spec.cap); i++) pushBits(bytes[i], 8);
    const maxBits = spec.totalData * 8;
    for (let i = 0; i < 4 && bits.length < maxBits; i++) bits.push(0);
    while (bits.length % 8 !== 0) bits.push(0);
    const padBytes = [0xec, 0x11];
    let pi = 0;
    while (bits.length < maxBits) pushBits(padBytes[pi++ % 2], 8);

    const dataCW = [];
    for (let i = 0; i < bits.length; i += 8) {
      let b = 0;
      for (let j = 0; j < 8; j++) b = (b << 1) | bits[i + j];
      dataCW.push(b);
    }

    // Split into blocks & compute RS ECC
    const blkSize = Math.floor(spec.totalData / spec.blocks);
    const dataBlocks = [];
    const ecBlocks = [];
    for (let b = 0; b < spec.blocks; b++) {
      const slice = dataCW.slice(b * blkSize, (b + 1) * blkSize);
      dataBlocks.push(slice);
      ecBlocks.push(Array.from(rsRemainder(slice, spec.ecPerBlk)));
    }
    const finalCW = [];
    for (let i = 0; i < blkSize; i++) for (let b = 0; b < spec.blocks; b++) finalCW.push(dataBlocks[b][i]);
    for (let i = 0; i < spec.ecPerBlk; i++) for (let b = 0; b < spec.blocks; b++) finalCW.push(ecBlocks[b][i]);

    const stream = [];
    for (const cw of finalCW) for (let i = 7; i >= 0; i--) stream.push((cw >>> i) & 1);

    // Build module grid & reserved mask
    const mod = Array.from({ length: size }, () => new Uint8Array(size));
    const res = Array.from({ length: size }, () => new Uint8Array(size));

    function setFn(r, c, v) {
      if (r >= 0 && c >= 0 && r < size && c < size) {
        mod[r][c] = v ? 1 : 0;
        res[r][c] = 1;
      }
    }

    function placeFinder(r0, c0) {
      for (let r = -1; r <= 7; r++) {
        for (let c = -1; c <= 7; c++) {
          const inBox = r >= 0 && r <= 6 && c >= 0 && c <= 6;
          const border = r === 0 || r === 6 || c === 0 || c === 6;
          const core = r >= 2 && r <= 4 && c >= 2 && c <= 4;
          setFn(r0 + r, c0 + c, inBox && (border || core));
        }
      }
    }
    placeFinder(0, 0);
    placeFinder(0, size - 7);
    placeFinder(size - 7, 0);

    // Alignment patterns
    for (const ar of spec.align) {
      for (const ac of spec.align) {
        if (res[ar][ac]) continue;
        for (let r = -2; r <= 2; r++) {
          for (let c = -2; c <= 2; c++) {
            const v = Math.abs(r) === 2 || Math.abs(c) === 2 || (r === 0 && c === 0);
            setFn(ar + r, ac + c, v);
          }
        }
      }
    }

    // Timing patterns + dark module
    for (let i = 8; i < size - 8; i++) {
      setFn(6, i, i % 2 === 0);
      setFn(i, 6, i % 2 === 0);
    }
    setFn(size - 8, 8, 1);

    // Reserve format info areas
    for (let i = 0; i < 9; i++) {
      if (i !== 6) { res[8][i] = 1; res[i][8] = 1; }
    }
    for (let i = size - 8; i < size; i++) { res[8][i] = 1; res[i][8] = 1; }

    // Reserve version info for ver >= 7
    if (ver >= 7) {
      let rem = ver;
      for (let i = 0; i < 12; i++) rem = (rem << 1) ^ ((rem >>> 11) * 0x1f25);
      const vBits = (ver << 12) | rem;
      for (let i = 0; i < 18; i++) {
        const bit = (vBits >>> i) & 1;
        const a = size - 11 + (i % 3);
        const b = Math.floor(i / 3);
        setFn(a, b, bit);
        setFn(b, a, bit);
      }
    }

    // Zigzag data placement with Mask Pattern 0 ((r + c) % 2 === 0)
    let bitIdx = 0;
    let upward = true;
    for (let right = size - 1; right >= 1; right -= 2) {
      if (right === 6) right = 5;
      for (let vert = 0; vert < size; vert++) {
        const r = upward ? size - 1 - vert : vert;
        for (let lr = 0; lr < 2; lr++) {
          const c = right - lr;
          if (!res[r][c]) {
            let bit = bitIdx < stream.length ? stream[bitIdx++] : 0;
            if ((r + c) % 2 === 0) bit ^= 1; // Mask 0
            mod[r][c] = bit;
          }
        }
      }
      upward = !upward;
    }

    // Format Info for ECC L (01) + Mask 0 (000) -> 01000 -> precomputed ISO BCH = 0x77c4
    const fmt = 0x77c4;
    for (let i = 0; i <= 5; i++) mod[8][i] = (fmt >>> (14 - i)) & 1;
    mod[8][7] = (fmt >>> 8) & 1;
    mod[8][8] = (fmt >>> 7) & 1;
    mod[7][8] = (fmt >>> 6) & 1;
    for (let i = 9; i < 15; i++) mod[14 - i][8] = (fmt >>> (14 - i)) & 1;
    for (let i = 0; i < 8; i++) mod[8][size - 1 - i] = (fmt >>> i) & 1;
    for (let i = 8; i < 15; i++) mod[size - 15 + i][8] = (fmt >>> i) & 1;

    return mod;
  }

  function drawQrMatrix(ctx, text, x, y, size) {
    const matrix = encodeQRMatrix(text);
    const n = matrix.length;
    const quiet = 2;
    const cell = size / (n + quiet * 2);
    ctx.fillStyle = "#FFFFFF";
    ctx.fillRect(x, y, size, size);
    ctx.fillStyle = "#0B1220";
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        if (matrix[r][c]) {
          ctx.fillRect(
            x + (c + quiet) * cell,
            y + (r + quiet) * cell,
            Math.ceil(cell),
            Math.ceil(cell)
          );
        }
      }
    }
  }

  function renderQrSvg(text, pxSize) {
    const matrix = encodeQRMatrix(text);
    const n = matrix.length;
    const quiet = 2;
    const total = n + quiet * 2;
    const rects = [];
    for (let r = 0; r < n; r++) {
      for (let c = 0; c < n; c++) {
        if (matrix[r][c]) rects.push(`<rect x="${c + quiet}" y="${r + quiet}" width="1" height="1" fill="#0B1220"/>`);
      }
    }
    const sz = pxSize || 96;
    return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${total} ${total}" width="${sz}" height="${sz}" role="img" aria-label="Verified QR Code"><rect width="${total}" height="${total}" fill="#FFFFFF"/>${rects.join("")}</svg>`;
  }

  window.CodeQuestQR = { encodeMatrix: encodeQRMatrix, drawToCanvas: drawQrMatrix, renderSvg: renderQrSvg };

  // ---------------------------------------------------------------------------
  // ULTRA-HD 2400x1700 (300 DPI) POLAR BLUEPRINT DIPLOMA GENERATOR
  // ---------------------------------------------------------------------------
  window.downloadUltraHDCertificate = function (meta) {
    const W = 2400;
    const H = 1700;
    const canvas = document.createElement("canvas");
    canvas.width = W;
    canvas.height = H;
    const ctx = canvas.getContext("2d");

    const bg = ctx.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, "#FFFFFF");
    bg.addColorStop(0.55, "#F6F8FB");
    bg.addColorStop(1, "#EEF2F7");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Subtle Polar Blueprint radial accents
    ctx.fillStyle = "rgba(29, 78, 216, 0.05)";
    ctx.beginPath(); ctx.arc(0, 0, 560, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "rgba(217, 119, 6, 0.05)";
    ctx.beginPath(); ctx.arc(W, H, 540, 0, Math.PI * 2); ctx.fill();

    // Precision architectural borders
    ctx.strokeStyle = "#0B1220";
    ctx.lineWidth = 14;
    ctx.strokeRect(64, 64, W - 128, H - 128);

    ctx.strokeStyle = "#1D4ED8";
    ctx.lineWidth = 4;
    ctx.strokeRect(92, 92, W - 184, H - 184);

    ctx.strokeStyle = "#CBD5E1";
    ctx.setLineDash([10, 10]);
    ctx.lineWidth = 2;
    ctx.strokeRect(114, 114, W - 228, H - 228);
    ctx.setLineDash([]);

    // Top Brand Crest
    ctx.fillStyle = "#1D4ED8";
    ctx.beginPath();
    ctx.roundRect(W / 2 - 220, 165, 68, 68, 16);
    ctx.fill();
    ctx.fillStyle = "#FFFFFF";
    ctx.font = "800 38px 'Space Grotesk', 'Plus Jakarta Sans', sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("Q", W / 2 - 186, 213);

    ctx.textAlign = "left";
    ctx.fillStyle = "#0B1220";
    ctx.font = "800 44px 'Space Grotesk', 'Plus Jakarta Sans', sans-serif";
    ctx.fillText("CODEQUEST", W / 2 - 134, 206);
    ctx.fillStyle = "#1D4ED8";
    ctx.font = "700 18px 'JetBrains Mono', monospace";
    ctx.fillText("INTERACTIVE ENGINEERING ACADEMY", W / 2 - 134, 234);

    // Certificate Title
    ctx.textAlign = "center";
    ctx.fillStyle = "#1D4ED8";
    ctx.font = "800 26px 'Space Grotesk', sans-serif";
    ctx.fillText("OFFICIAL CERTIFICATE OF ENGINEERING COMPETENCE", W / 2, 340);

    ctx.fillStyle = "#D97706";
    ctx.fillRect(W / 2 - 90, 366, 180, 6);

    ctx.fillStyle = "#475569";
    ctx.font = "500 30px 'Plus Jakarta Sans', sans-serif";
    ctx.fillText("This officially certifies that", W / 2, 460);

    // Recipient Name
    ctx.fillStyle = "#0B1220";
    ctx.font = "800 84px 'Space Grotesk', 'Plus Jakarta Sans', sans-serif";
    ctx.fillText(meta.studentName || "CodeQuest Learner", W / 2, 575);

    ctx.fillStyle = "#475569";
    ctx.font = "600 26px 'JetBrains Mono', Consolas, monospace";
    const idLine = meta.studentId ? `ID: ${meta.studentId}  •  ${meta.batch || "CodeQuest BD Cohort"}` : (meta.batch || "CodeQuest BD Cohort");
    ctx.fillText(idLine, W / 2, 635);

    ctx.fillStyle = "#475569";
    ctx.font = "500 28px 'Plus Jakarta Sans', sans-serif";
    ctx.fillText("has successfully mastered all required syntax labs & automated checks for", W / 2, 725);

    // Course Track Box
    ctx.fillStyle = "#EFF6FF";
    ctx.strokeStyle = "#BFDBFE";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.roundRect(W / 2 - 640, 770, 1280, 150, 24);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "#0B1220";
    ctx.font = "800 50px 'Space Grotesk', sans-serif";
    ctx.fillText(meta.courseTitle || "Full-Stack Interactive Engineering", W / 2, 845);
    ctx.fillStyle = "#1D4ED8";
    ctx.font = "700 24px 'JetBrains Mono', monospace";
    ctx.fillText(`MASTERY SCORE: ${meta.masteryScore || 100}%  •  VERIFIED HMAC-SHA256 LEDGER`, W / 2, 895);

    // Footer Grid: Signature, Gold Seal, Real ISO-18004 QR Code
    const footY = 1290;

    ctx.textAlign = "left";
    ctx.fillStyle = "#0B1220";
    ctx.font = "italic 700 42px Georgia, serif";
    ctx.fillText("Md. Najmus Sakib", 220, footY);
    ctx.strokeStyle = "#94A3B8";
    ctx.lineWidth = 2;
    ctx.beginPath(); ctx.moveTo(220, footY + 22); ctx.lineTo(660, footY + 22); ctx.stroke();
    ctx.fillStyle = "#475569";
    ctx.font = "700 20px 'Plus Jakarta Sans', sans-serif";
    ctx.fillText("LEAD ARCHITECT & FOUNDER, CODEQUEST BD", 220, footY + 58);
    ctx.font = "500 18px 'JetBrains Mono', monospace";
    ctx.fillText(`ISSUED: ${meta.issuedDate || new Date().toISOString().slice(0, 10)}`, 220, footY + 92);

    // Verified Gold/Cobalt Seal
    ctx.save();
    ctx.translate(W / 2, footY + 15);
    ctx.fillStyle = "#D97706";
    ctx.beginPath(); ctx.arc(0, 0, 96, 0, Math.PI * 2); ctx.fill();
    ctx.fillStyle = "#1D4ED8";
    ctx.beginPath(); ctx.arc(0, 0, 82, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "#FBBF24";
    ctx.lineWidth = 4;
    ctx.beginPath(); ctx.arc(0, 0, 70, 0, Math.PI * 2); ctx.stroke();
    ctx.fillStyle = "#FFFFFF";
    ctx.textAlign = "center";
    ctx.font = "800 22px 'Space Grotesk', sans-serif";
    ctx.fillText("VERIFIED", 0, -6);
    ctx.fillStyle = "#FBBF24";
    ctx.font = "700 18px 'JetBrains Mono', monospace";
    ctx.fillText("300 DPI", 0, 22);
    ctx.restore();

    // Real Scannable ISO-18004 QR Code + Credential ID
    const verifyUrl = meta.verifyUrl || `https://codequest-bd.vercel.app/verify/${meta.credentialId || "CQ-VERIFIED"}/`;
    drawQrMatrix(ctx, verifyUrl, W - 440, footY - 125, 220);
    ctx.strokeStyle = "#CBD5E1";
    ctx.lineWidth = 2;
    ctx.strokeRect(W - 440, footY - 125, 220, 220);

    ctx.textAlign = "right";
    ctx.fillStyle = "#0B1220";
    ctx.font = "700 20px 'JetBrains Mono', monospace";
    ctx.fillText(meta.credentialId || "CQ-BD-VERIFIED", W - 220, footY + 132);
    ctx.fillStyle = "#475569";
    ctx.font = "500 15px 'JetBrains Mono', monospace";
    ctx.fillText(`HMAC: ${(meta.sha256 || "").slice(0, 24)}...`, W - 220, footY + 160);

    const link = document.createElement("a");
    link.download = `CodeQuest_Certificate_${(meta.credentialId || "Diploma").replace(/[^a-zA-Z0-9_-]/g, "")}_300DPI.png`;
    link.href = canvas.toDataURL("image/png", 1.0);
    link.click();
  };
})();
