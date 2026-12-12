(function () {
  "use strict";

  const CATEGORY_PALETTE = [
    "#4f46e5",
    "#0d9488",
    "#0284c7",
    "#f59e0b",
    "#e11d48",
    "#7c3aed",
    "#10b981",
    "#64748b"
  ];

  function getThemeColors() {
    const isDark = document.documentElement.getAttribute("data-theme") === "dark";
    return {
      isDark,
      textPrimary: isDark ? "#f8fafc" : "#0f172a",
      textMuted: isDark ? "#94a3b8" : "#475569",
      grid: isDark ? "#1f2937" : "#e2e8f0",
      cardBg: isDark ? "#111827" : "#ffffff",
      pillBg: isDark ? "rgba(17, 24, 39, 0.94)" : "rgba(255, 255, 255, 0.95)",
      pillBorder: isDark ? "#334155" : "#cbd5e1",
      incomeBar: isDark ? "#2dd4bf" : "#0d9488",
      withinBar: isDark ? "#818cf8" : "#4f46e5",
      overBar: isDark ? "#fb7185" : "#e11d48",
      budgetLine: isDark ? "#f8fafc" : "#0f172a",
      gaugeTrack: isDark ? "#1e293b" : "#e2e8f0"
    };
  }

  function setupCanvas(canvas, minW, minH) {
    const rect = canvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    const width = Math.max(rect.width, minW || 220);
    const height = Math.max(rect.height, minH || 130);
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { ctx, width, height };
  }

  function formatCompactCurrency(val) {
    const abs = Math.abs(val);
    const sign = val < 0 ? "-" : "";
    if (abs >= 100000) {
      return sign + "₹" + (abs / 100000).toFixed(1) + "L";
    }
    if (abs >= 1000) {
      return sign + "₹" + (abs / 1000).toFixed(0) + "k";
    }
    return sign + "₹" + abs.toFixed(0);
  }

  function formatFullCurrency(val) {
    return "₹" + Number(val).toLocaleString("en-IN", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  }

  function formatMonthLabel(ym) {
    const parts = ym.split("-");
    if (parts.length !== 2) return ym;
    const names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    const mIdx = parseInt(parts[1], 10) - 1;
    return (names[mIdx] || parts[1]) + " " + parts[0].slice(2);
  }

  function setTooltipContent(tooltipEl, title, lines) {
    tooltipEl.textContent = "";
    const strong = document.createElement("strong");
    strong.textContent = title;
    tooltipEl.appendChild(strong);
    lines.forEach((line) => {
      tooltipEl.appendChild(document.createElement("br"));
      tooltipEl.appendChild(document.createTextNode(line));
    });
  }

  function drawEmptyMessage(ctx, width, height, message, color) {
    ctx.clearRect(0, 0, width, height);
    ctx.fillStyle = color;
    ctx.font = "13px Inter, 'Segoe UI', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText(message, width / 2, height / 2);
  }

  function drawRoundedTopBar(ctx, x, y, w, h, r) {
    const radius = Math.min(r, h / 2, w / 2);
    ctx.beginPath();
    ctx.moveTo(x, y + h);
    ctx.lineTo(x, y + radius);
    ctx.quadraticCurveTo(x, y, x + radius, y);
    ctx.lineTo(x + w - radius, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + radius);
    ctx.lineTo(x + w, y + h);
    ctx.closePath();
    ctx.fill();
  }

  function renderCashflowBarChart(canvas, tooltipEl, monthlyData, budgetLimit) {
    const theme = getThemeColors();
    const { ctx, width, height } = setupCanvas(canvas, 260, 220);
    const hitBoxes = [];

    if (!monthlyData.length) {
      drawEmptyMessage(ctx, width, height, "No transaction data for selected period", theme.textMuted);
      return;
    }

    ctx.clearRect(0, 0, width, height);
    const pad = { top: 26, right: 16, bottom: 32, left: 56 };
    const chartW = width - pad.left - pad.right;
    const chartH = height - pad.top - pad.bottom;

    const maxVal = Math.max(
      ...monthlyData.map((d) => Math.max(d.income, d.expense)),
      budgetLimit || 0,
      1000
    );
    const yMax = Math.ceil((maxVal * 1.15) / 10000) * 10000;

    const ticks = 4;
    ctx.font = "11px Inter, 'Segoe UI', sans-serif";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";

    for (let i = 0; i <= ticks; i++) {
      const value = (yMax / ticks) * i;
      const y = pad.top + chartH - (value / yMax) * chartH;

      ctx.strokeStyle = theme.grid;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(pad.left, y);
      ctx.lineTo(pad.left + chartW, y);
      ctx.stroke();

      ctx.fillStyle = theme.textMuted;
      ctx.fillText(formatCompactCurrency(value), pad.left - 8, y);
    }

    const slotW = chartW / monthlyData.length;
    const groupW = Math.min(48, Math.max(18, slotW * 0.64));
    const singleW = Math.max(7, (groupW - 4) / 2);

    monthlyData.forEach((item, index) => {
      const centerX = pad.left + index * slotW + slotW / 2;
      const incX = centerX - singleW - 2;
      const expX = centerX + 2;

      const incH = (item.income / yMax) * chartH;
      const expH = (item.expense / yMax) * chartH;
      const incY = pad.top + chartH - incH;
      const expY = pad.top + chartH - expH;
      const isOver = budgetLimit > 0 && item.expense > budgetLimit;

      ctx.fillStyle = theme.incomeBar;
      drawRoundedTopBar(ctx, incX, incY, singleW, incH, 3);

      ctx.fillStyle = isOver ? theme.overBar : theme.withinBar;
      drawRoundedTopBar(ctx, expX, expY, singleW, expH, 3);

      ctx.fillStyle = theme.textMuted;
      ctx.font = "11px Inter, 'Segoe UI', sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      ctx.fillText(formatMonthLabel(item.month), centerX, pad.top + chartH + 8);

      hitBoxes.push({
        x: pad.left + index * slotW,
        w: slotW,
        month: item.month,
        income: item.income,
        expense: item.expense,
        savings: item.income - item.expense,
        isOver
      });
    });

    if (budgetLimit > 0 && budgetLimit <= yMax) {
      const budgetY = pad.top + chartH - (budgetLimit / yMax) * chartH;
      ctx.save();
      ctx.setLineDash([5, 4]);
      ctx.strokeStyle = theme.budgetLine;
      ctx.lineWidth = 1.5;
      ctx.beginPath();
      ctx.moveTo(pad.left, budgetY);
      ctx.lineTo(pad.left + chartW, budgetY);
      ctx.stroke();
      ctx.restore();

      const labelText = "Budget: " + formatCompactCurrency(budgetLimit);
      ctx.font = "600 10px Inter, 'Segoe UI', sans-serif";
      const pillPadX = 6;
      const pillH = 16;
      const pillW = ctx.measureText(labelText).width + pillPadX * 2;
      const pillX = pad.left + chartW - pillW - 4;
      const pillY = Math.max(4, pad.top - 18);

      ctx.fillStyle = theme.pillBg;
      ctx.strokeStyle = theme.pillBorder;
      ctx.lineWidth = 1;
      ctx.beginPath();
      if (typeof ctx.roundRect === "function") {
        ctx.roundRect(pillX, pillY, pillW, pillH, 4);
      } else {
        ctx.rect(pillX, pillY, pillW, pillH);
      }
      ctx.fill();
      ctx.stroke();

      ctx.fillStyle = theme.textPrimary;
      ctx.textAlign = "left";
      ctx.textBaseline = "middle";
      ctx.fillText(labelText, pillX + pillPadX, pillY + pillH / 2 + 0.5);
    }

    canvas.onmousemove = function (e) {
      const rect = canvas.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;
      const hit = hitBoxes.find(
        (b) => mx >= b.x && mx <= b.x + b.w && my >= pad.top && my <= pad.top + chartH
      );
      if (hit) {
        setTooltipContent(tooltipEl, formatMonthLabel(hit.month), [
          "Income: " + formatFullCurrency(hit.income),
          "Expenses: " + formatFullCurrency(hit.expense),
          "Net Savings: " + formatFullCurrency(hit.savings)
        ]);
        tooltipEl.style.left = Math.min(mx + 12, rect.width - 175) + "px";
        tooltipEl.style.top = Math.max(my - 54, 8) + "px";
        tooltipEl.classList.remove("hidden");
      } else {
        tooltipEl.classList.add("hidden");
      }
    };

    canvas.onmouseleave = function () {
      tooltipEl.classList.add("hidden");
    };
  }

  function renderSavingsTrendChart(canvas, tooltipEl, monthlyData) {
    const theme = getThemeColors();
    const { ctx, width, height } = setupCanvas(canvas, 240, 220);

    if (!monthlyData.length) {
      drawEmptyMessage(ctx, width, height, "No trend data available", theme.textMuted);
      return;
    }

    ctx.clearRect(0, 0, width, height);
    const pad = { top: 24, right: 20, bottom: 32, left: 56 };
    const chartW = width - pad.left - pad.right;
    const chartH = height - pad.top - pad.bottom;

    let running = 0;
    const points = monthlyData.map((d) => {
      const net = d.income - d.expense;
      running += net;
      return { month: d.month, net, cumulative: running };
    });

    const maxVal = Math.max(...points.map((p) => Math.max(p.cumulative, p.net)), 1000);
    const minVal = Math.min(...points.map((p) => Math.min(p.cumulative, p.net)), 0);
    const span = Math.max(maxVal - minVal, 1000);
    const yMin = minVal < 0 ? Math.floor(minVal * 1.15) : 0;
    const yMax = Math.ceil((maxVal * 1.12) / 10000) * 10000;
    const range = Math.max(yMax - yMin, span);

    const ticks = 4;
    ctx.font = "11px Inter, 'Segoe UI', sans-serif";
    ctx.textAlign = "right";
    ctx.textBaseline = "middle";
    for (let i = 0; i <= ticks; i++) {
      const val = yMin + (range / ticks) * i;
      const y = pad.top + chartH - ((val - yMin) / range) * chartH;
      ctx.strokeStyle = theme.grid;
      ctx.lineWidth = 1;
      ctx.beginPath();
      ctx.moveTo(pad.left, y);
      ctx.lineTo(pad.left + chartW, y);
      ctx.stroke();

      ctx.fillStyle = theme.textMuted;
      ctx.fillText(formatCompactCurrency(val), pad.left - 8, y);
    }

    const stepX = points.length > 1 ? chartW / (points.length - 1) : chartW / 2;
    const coords = points.map((p, i) => ({
      ...p,
      x: points.length > 1 ? pad.left + i * stepX : pad.left + chartW / 2,
      yCum: pad.top + chartH - ((p.cumulative - yMin) / range) * chartH,
      yNet: pad.top + chartH - ((p.net - yMin) / range) * chartH
    }));

    // Shaded area under cumulative curve
    if (coords.length > 1) {
      const grad = ctx.createLinearGradient(0, pad.top, 0, pad.top + chartH);
      grad.addColorStop(0, "rgba(79, 70, 229, 0.24)");
      grad.addColorStop(1, "rgba(79, 70, 229, 0.01)");
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.moveTo(coords[0].x, pad.top + chartH);
      coords.forEach((c) => ctx.lineTo(c.x, c.yCum));
      ctx.lineTo(coords[coords.length - 1].x, pad.top + chartH);
      ctx.closePath();
      ctx.fill();

      // Cumulative line
      ctx.strokeStyle = theme.withinBar;
      ctx.lineWidth = 2.5;
      ctx.beginPath();
      coords.forEach((c, idx) => (idx === 0 ? ctx.moveTo(c.x, c.yCum) : ctx.lineTo(c.x, c.yCum)));
      ctx.stroke();

      // Monthly net dashed line
      ctx.save();
      ctx.setLineDash([4, 4]);
      ctx.strokeStyle = theme.incomeBar;
      ctx.lineWidth = 2;
      ctx.beginPath();
      coords.forEach((c, idx) => (idx === 0 ? ctx.moveTo(c.x, c.yNet) : ctx.lineTo(c.x, c.yNet)));
      ctx.stroke();
      ctx.restore();
    }

    coords.forEach((c) => {
      ctx.fillStyle = theme.withinBar;
      ctx.beginPath();
      ctx.arc(c.x, c.yCum, 4.2, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = theme.incomeBar;
      ctx.beginPath();
      ctx.arc(c.x, c.yNet, 3.6, 0, Math.PI * 2);
      ctx.fill();

      ctx.fillStyle = theme.textMuted;
      ctx.font = "11px Inter, 'Segoe UI', sans-serif";
      ctx.textAlign = "center";
      ctx.textBaseline = "top";
      ctx.fillText(formatMonthLabel(c.month), c.x, pad.top + chartH + 8);
    });

    canvas.onmousemove = function (e) {
      const rect = canvas.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;
      let nearest = null;
      let minDist = Infinity;
      coords.forEach((c) => {
        const d = Math.abs(mx - c.x);
        if (d < minDist && d <= 36) {
          minDist = d;
          nearest = c;
        }
      });
      if (nearest) {
        setTooltipContent(tooltipEl, formatMonthLabel(nearest.month), [
          "Cumulative: " + formatFullCurrency(nearest.cumulative),
          "Monthly Net: " + formatFullCurrency(nearest.net)
        ]);
        tooltipEl.style.left = Math.min(mx + 12, rect.width - 175) + "px";
        tooltipEl.style.top = Math.max(my - 48, 8) + "px";
        tooltipEl.classList.remove("hidden");
      } else {
        tooltipEl.classList.add("hidden");
      }
    };

    canvas.onmouseleave = function () {
      tooltipEl.classList.add("hidden");
    };
  }

  function renderCategoryPieChart(canvas, tooltipEl, legendEl, categoryData, onSelectCategory) {
    const theme = getThemeColors();
    const { ctx, width, height } = setupCanvas(canvas, 190, 190);
    const pieSlices = [];
    legendEl.innerHTML = "";

    const total = categoryData.reduce((sum, item) => sum + item.total, 0);
    if (!categoryData.length || total <= 0) {
      drawEmptyMessage(ctx, width, height, "No expenses in period", theme.textMuted);
      const emptyLi = document.createElement("li");
      emptyLi.textContent = "Add an expense to view category breakdown.";
      emptyLi.style.color = theme.textMuted;
      legendEl.appendChild(emptyLi);
      return;
    }

    ctx.clearRect(0, 0, width, height);
    const cx = width / 2;
    const cy = height / 2;
    const radius = Math.min(width, height) / 2 - 8;
    const innerRadius = radius * 0.56;
    let startAngle = -Math.PI / 2;

    categoryData.forEach((item, index) => {
      const sliceAngle = (item.total / total) * Math.PI * 2;
      const endAngle = startAngle + sliceAngle;
      const color = CATEGORY_PALETTE[index % CATEGORY_PALETTE.length];

      ctx.beginPath();
      ctx.moveTo(cx, cy);
      ctx.arc(cx, cy, radius, startAngle, endAngle);
      ctx.closePath();
      ctx.fillStyle = color;
      ctx.fill();
      ctx.strokeStyle = theme.cardBg;
      ctx.lineWidth = 2;
      ctx.stroke();

      pieSlices.push({
        startAngle,
        endAngle,
        category: item.category,
        total: item.total,
        percent: ((item.total / total) * 100).toFixed(1)
      });

      const li = document.createElement("li");
      li.title = "Click to view " + item.category + " transactions";
      const left = document.createElement("span");
      left.className = "legend-left";
      const swatch = document.createElement("span");
      swatch.className = "legend-swatch";
      swatch.style.backgroundColor = color;
      const name = document.createElement("span");
      name.className = "legend-name";
      name.textContent = item.category;
      left.appendChild(swatch);
      left.appendChild(name);

      const val = document.createElement("span");
      val.className = "legend-val";
      val.textContent = ((item.total / total) * 100).toFixed(1) + "%";

      li.appendChild(left);
      li.appendChild(val);
      if (typeof onSelectCategory === "function") {
        li.addEventListener("click", () => onSelectCategory(item.category));
      }
      legendEl.appendChild(li);

      startAngle = endAngle;
    });

    ctx.beginPath();
    ctx.arc(cx, cy, innerRadius, 0, Math.PI * 2);
    ctx.fillStyle = theme.cardBg;
    ctx.fill();

    ctx.fillStyle = theme.textMuted;
    ctx.font = "600 10px Inter, 'Segoe UI', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "bottom";
    ctx.fillText("SPENT", cx, cy - 2);

    ctx.fillStyle = theme.textPrimary;
    ctx.font = "700 13px Inter, 'Segoe UI', sans-serif";
    ctx.textBaseline = "top";
    ctx.fillText(formatCompactCurrency(total), cx, cy + 2);

    canvas.onmousemove = function (e) {
      const rect = canvas.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;
      const dx = mx - cx;
      const dy = my - cy;
      const dist = Math.sqrt(dx * dx + dy * dy);
      if (dist < innerRadius || dist > radius) {
        tooltipEl.classList.add("hidden");
        return;
      }
      let angle = Math.atan2(dy, dx);
      if (angle < -Math.PI / 2) angle += Math.PI * 2;
      const slice = pieSlices.find((s) => angle >= s.startAngle && angle <= s.endAngle);
      if (slice) {
        setTooltipContent(tooltipEl, slice.category, [
          formatFullCurrency(slice.total) + " (" + slice.percent + "%)"
        ]);
        tooltipEl.style.left = Math.min(mx + 10, rect.width - 150) + "px";
        tooltipEl.style.top = Math.max(my - 42, 6) + "px";
        tooltipEl.classList.remove("hidden");
      } else {
        tooltipEl.classList.add("hidden");
      }
    };

    canvas.onmouseleave = function () {
      tooltipEl.classList.add("hidden");
    };
  }

  function renderHealthGaugeChart(canvas, score, grade) {
    const theme = getThemeColors();
    const { ctx, width, height } = setupCanvas(canvas, 200, 120);
    ctx.clearRect(0, 0, width, height);

    const cx = width / 2;
    const cy = height - 18;
    const radius = Math.min(width * 0.42, height - 28);
    const pct = Math.max(0, Math.min(100, Number(score) || 0)) / 100;

    ctx.lineWidth = 14;
    ctx.lineCap = "round";

    ctx.strokeStyle = theme.gaugeTrack;
    ctx.beginPath();
    ctx.arc(cx, cy, radius, Math.PI, Math.PI * 2);
    ctx.stroke();

    const activeColor = score >= 80 ? theme.incomeBar : score >= 65 ? "#d97706" : theme.overBar;
    ctx.strokeStyle = activeColor;
    ctx.beginPath();
    ctx.arc(cx, cy, radius, Math.PI, Math.PI + Math.PI * pct);
    ctx.stroke();

    ctx.fillStyle = theme.textPrimary;
    ctx.font = "700 22px Inter, 'Segoe UI', sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "bottom";
    ctx.fillText(score.toFixed(1), cx, cy - 10);

    ctx.fillStyle = theme.textMuted;
    ctx.font = "600 11px Inter, 'Segoe UI', sans-serif";
    ctx.textBaseline = "top";
    ctx.fillText("Grade " + grade + " / 100", cx, cy - 6);
  }

  window.DashboardCharts = {
    CATEGORY_PALETTE,
    renderCashflowBarChart,
    renderSavingsTrendChart,
    renderCategoryPieChart,
    renderHealthGaugeChart
  };
})();
