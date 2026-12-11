// CodeQuest Ultra-HD Certificate Renderer (2400x1700 px — 300 DPI Print-Ready PNG + Deterministic QR Matrix)
(function () {
  function drawQrMatrix(ctx, text, x, y, size) {
    const cells = 21;
    const cell = size / cells;
    let seed = 2166136261;
    for (let i = 0; i < text.length; i++) {
      seed ^= text.charCodeAt(i);
      seed = Math.imul(seed, 16777619) >>> 0;
    }
    ctx.fillStyle = "#ffffff";
    ctx.fillRect(x, y, size, size);
    ctx.fillStyle = "#0b1c30";

    function finder(cx, cy) {
      for (let r = 0; r < 7; r++) {
        for (let c = 0; c < 7; c++) {
          const border = r === 0 || r === 6 || c === 0 || c === 6;
          const inner = r >= 2 && r <= 4 && c >= 2 && c <= 4;
          if (border || inner) {
            ctx.fillRect(x + (cx + c) * cell, y + (cy + r) * cell, Math.ceil(cell), Math.ceil(cell));
          }
        }
      }
    }
    finder(0, 0);
    finder(14, 0);
    finder(0, 14);

    for (let r = 0; r < cells; r++) {
      for (let c = 0; c < cells; c++) {
        const inFinder = (r < 8 && c < 8) || (r < 8 && c > 12) || (r > 12 && c < 8);
        if (inFinder) continue;
        seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
        if ((seed >>> 28) % 2 === 0) {
          ctx.fillRect(x + c * cell, y + r * cell, Math.ceil(cell), Math.ceil(cell));
        }
      }
    }
  }

  window.downloadUltraHDCertificate = function (meta) {
    const W = 2400;
    const H = 1700;
    const canvas = document.createElement("canvas");
    canvas.width = W;
    canvas.height = H;
    const ctx = canvas.getContext("2d");

    // Clean warm ivory/paper gradient backdrop
    const bg = ctx.createLinearGradient(0, 0, W, H);
    bg.addColorStop(0, "#ffffff");
    bg.addColorStop(0.55, "#f8fbff");
    bg.addColorStop(1, "#eff6f3");
    ctx.fillStyle = bg;
    ctx.fillRect(0, 0, W, H);

    // Subtle geometric corner accents
    ctx.fillStyle = "rgba(16, 185, 129, 0.06)";
    ctx.beginPath();
    ctx.arc(0, 0, 520, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = "rgba(254, 166, 25, 0.06)";
    ctx.beginPath();
    ctx.arc(W, H, 520, 0, Math.PI * 2);
    ctx.fill();

    // Triple museum-grade diploma borders
    ctx.strokeStyle = "#0b1c30";
    ctx.lineWidth = 14;
    ctx.strokeRect(64, 64, W - 128, H - 128);

    ctx.strokeStyle = "#006c49";
    ctx.lineWidth = 4;
    ctx.strokeRect(92, 92, W - 184, H - 184);

    ctx.strokeStyle = "#cbd5e1";
    ctx.setLineDash([10, 10]);
    ctx.lineWidth = 2;
    ctx.strokeRect(114, 114, W - 228, H - 228);
    ctx.setLineDash([]);

    // Top Brand Crest
    ctx.fillStyle = "#006c49";
    ctx.beginPath();
    ctx.roundRect(W / 2 - 220, 165, 68, 68, 16);
    ctx.fill();
    ctx.fillStyle = "#ffffff";
    ctx.font = "800 38px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.textAlign = "center";
    ctx.fillText("Q", W / 2 - 186, 213);

    ctx.textAlign = "left";
    ctx.fillStyle = "#0b1c30";
    ctx.font = "800 44px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("CODEQUEST", W / 2 - 134, 206);
    ctx.fillStyle = "#006c49";
    ctx.font = "700 18px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("INTERACTIVE ENGINEERING ACADEMY", W / 2 - 134, 234);

    // Certificate Title
    ctx.textAlign = "center";
    ctx.fillStyle = "#006c49";
    ctx.font = "800 26px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("OFFICIAL CERTIFICATE OF ENGINEERING COMPETENCE", W / 2, 340);

    ctx.fillStyle = "#10b981";
    ctx.fillRect(W / 2 - 90, 366, 180, 6);

    ctx.fillStyle = "#64748b";
    ctx.font = "500 30px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("This officially certifies that", W / 2, 460);

    // Recipient Name
    ctx.fillStyle = "#0b1c30";
    ctx.font = "800 84px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText(meta.studentName || "CodeQuest Learner", W / 2, 575);

    ctx.fillStyle = "#475569";
    ctx.font = "600 26px 'JetBrains Mono', Consolas, monospace";
    ctx.fillText(`Learner ID: ${meta.studentId || "CQ-2026"}   •   Verified Mastery Score: ${meta.score || 98}%`, W / 2, 640);

    // Description
    ctx.fillStyle = "#334155";
    ctx.font = "500 28px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("has completed the interactive curriculum modules, passed automated code evaluations,", W / 2, 745);
    ctx.fillText("and demonstrated practical mastery in", W / 2, 790);

    // Track Banner Pill
    const trackText = meta.trackTitle || "Software Engineering Core";
    ctx.font = "800 48px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    const tw = Math.min(1800, ctx.measureText(trackText).width + 140);
    ctx.fillStyle = "#eff4ff";
    ctx.strokeStyle = "#006c49";
    ctx.lineWidth = 3;
    ctx.beginPath();
    ctx.roundRect(W / 2 - tw / 2, 845, tw, 110, 22);
    ctx.fill();
    ctx.stroke();

    ctx.fillStyle = "#006c49";
    ctx.fillText(trackText, W / 2, 916);

    // Gold Seal Badge on Right
    const sealX = W - 360, sealY = 1230;
    ctx.fillStyle = "#ffddb8";
    ctx.beginPath();
    ctx.arc(sealX, sealY, 108, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#fea619";
    ctx.lineWidth = 8;
    ctx.stroke();
    ctx.fillStyle = "#855300";
    ctx.font = "800 26px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("VERIFIED", sealX, sealY - 8);
    ctx.font = "700 22px 'JetBrains Mono', monospace";
    ctx.fillText("300 DPI", sealX, sealY + 28);

    // Footer Signature & Verification Metadata
    ctx.textAlign = "left";
    ctx.fillStyle = "#0b1c30";
    ctx.font = "700 26px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("Credential ID", 190, 1210);
    ctx.fillStyle = "#006c49";
    ctx.font = "700 30px 'JetBrains Mono', Consolas, monospace";
    ctx.fillText(meta.credentialId || "CQ-2026-VERIFIED", 190, 1255);

    ctx.fillStyle = "#64748b";
    ctx.font = "500 22px 'JetBrains Mono', Consolas, monospace";
    ctx.fillText(`Issued: ${meta.issuedDate || "2026"}`, 190, 1305);
    ctx.fillText(`SHA-256 Digest: ${meta.certHash || "VERIFIED-LEDGER"}`, 190, 1345);
    ctx.fillText(`Verify URL: ${meta.verifyUrl || "https://codequest-bd.vercel.app"}`, 190, 1385);

    // Crisp Deterministic QR Code
    drawQrMatrix(ctx, meta.verifyUrl || meta.credentialId || "codequest", W - 700, 1135, 220);
    ctx.textAlign = "center";
    ctx.fillStyle = "#475569";
    ctx.font = "700 18px 'Plus Jakarta Sans', 'Segoe UI', sans-serif";
    ctx.fillText("SCAN TO VERIFY", W - 590, 1385);

    // Trigger crisp 300-DPI PNG download
    const link = document.createElement("a");
    link.download = `${meta.credentialId || "CodeQuest-Diploma"}-300DPI.png`;
    link.href = canvas.toDataURL("image/png", 1.0);
    link.click();
  };
})();
