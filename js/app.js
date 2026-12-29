(function () {
  "use strict";

  const STORAGE_KEYS = {
    transactions: "finpulse_transactions_v3",
    budget: "finpulse_monthly_budget_v3",
    categoryBudgets: "finpulse_category_budgets_v3",
    savingsGoal: "finpulse_savings_goal_v3",
    theme: "finpulse_theme_v3"
  };

  const defaults = window.EXPENSE_TRACKER_DEFAULTS;

  const VIEW_META = {
    overview: {
      title: "Executive Financial Overview",
      subtitle: "Cashflow analytics, budget compliance & spending intelligence"
    },
    ledger: {
      title: "Transaction Ledger",
      subtitle: "Search, sort, edit, export & audit individual records"
    },
    budgets: {
      title: "Budgets & Savings Goals",
      subtitle: "Configure monthly spending ceilings, category caps & wealth milestones"
    },
    datalab: {
      title: "Data Quality Lab & IQR Inspector",
      subtitle: "Browser-side CSV cleaning, deduplication, Tukey outlier audit & exports"
    }
  };

  const state = {
    activeView: "overview",
    theme: "light",
    transactions: [],
    monthlyBudget: defaults.monthlyBudget,
    savingsGoal: defaults.savingsGoal || 200000,
    categoryBudgets: { ...defaults.categoryBudgets },
    monthFilter: "all",
    typeFilter: "all",
    categoryFilter: "all",
    searchQuery: "",
    sortKey: "date",
    sortDir: "desc",
    pageSize: 12,
    currentPage: 1,
    lastImportSummary: "96 canonical records loaded"
  };

  const els = {
    sidebar: document.getElementById("sidebar"),
    sidebarBackdrop: document.getElementById("sidebarBackdrop"),
    openSidebarBtn: document.getElementById("openSidebarBtn"),
    closeSidebarBtn: document.getElementById("closeSidebarBtn"),
    navItems: Array.from(document.querySelectorAll(".nav-item")),
    navTxCount: document.getElementById("navTxCount"),
    themeToggleBtn: document.getElementById("themeToggleBtn"),
    themeToggleIcon: document.getElementById("themeToggleIcon"),
    themeToggleLabel: document.getElementById("themeToggleLabel"),

    pageTitle: document.getElementById("pageTitle"),
    pageSubtitle: document.getElementById("pageSubtitle"),
    monthFilter: document.getElementById("monthFilter"),
    openAddModalBtn: document.getElementById("openAddModalBtn"),

    budgetAlert: document.getElementById("budgetAlert"),
    budgetAlertBadge: document.getElementById("budgetAlertBadge"),
    budgetAlertMessage: document.getElementById("budgetAlertMessage"),
    budgetProgressBar: document.getElementById("budgetProgressBar"),
    budgetProgressText: document.getElementById("budgetProgressText"),

    totalIncomeValue: document.getElementById("totalIncomeValue"),
    totalIncomeMeta: document.getElementById("totalIncomeMeta"),
    totalExpensesValue: document.getElementById("totalExpensesValue"),
    totalExpensesMeta: document.getElementById("totalExpensesMeta"),
    totalSavingsValue: document.getElementById("totalSavingsValue"),
    savingsRateBadge: document.getElementById("savingsRateBadge"),
    totalSavingsMeta: document.getElementById("totalSavingsMeta"),
    monthlyBudgetValue: document.getElementById("monthlyBudgetValue"),
    budgetStatusTag: document.getElementById("budgetStatusTag"),
    monthlyBudgetMeta: document.getElementById("monthlyBudgetMeta"),
    healthScoreValue: document.getElementById("healthScoreValue"),
    healthGradeBadge: document.getElementById("healthGradeBadge"),
    forecastMeta: document.getElementById("forecastMeta"),

    cashflowBarChart: document.getElementById("cashflowBarChart"),
    cashflowTooltip: document.getElementById("cashflowTooltip"),
    savingsTrendChart: document.getElementById("savingsTrendChart"),
    savingsTooltip: document.getElementById("savingsTooltip"),
    categoryPieChart: document.getElementById("categoryPieChart"),
    pieChartTooltip: document.getElementById("pieChartTooltip"),
    categoryLegend: document.getElementById("categoryLegend"),
    pieChartSubtitle: document.getElementById("pieChartSubtitle"),
    catBudgetSubtitle: document.getElementById("catBudgetSubtitle"),
    categoryBulletList: document.getElementById("categoryBulletList"),
    healthGaugeChart: document.getElementById("healthGaugeChart"),
    smartInsightsList: document.getElementById("smartInsightsList"),

    historyCountText: document.getElementById("historyCountText"),
    searchInput: document.getElementById("searchInput"),
    typeFilter: document.getElementById("typeFilter"),
    categoryFilter: document.getElementById("categoryFilter"),
    pageSizeSelect: document.getElementById("pageSizeSelect"),
    exportFilteredCsvBtn: document.getElementById("exportFilteredCsvBtn"),
    fltInflow: document.getElementById("fltInflow"),
    fltOutflow: document.getElementById("fltOutflow"),
    fltNet: document.getElementById("fltNet"),
    sortButtons: Array.from(document.querySelectorAll(".sort-btn")),
    transactionTableBody: document.getElementById("transactionTableBody"),
    emptyState: document.getElementById("emptyState"),
    paginationBar: document.getElementById("paginationBar"),
    paginationInfo: document.getElementById("paginationInfo"),
    prevPageBtn: document.getElementById("prevPageBtn"),
    nextPageBtn: document.getElementById("nextPageBtn"),

    budgetForm: document.getElementById("budgetForm"),
    budgetInput: document.getElementById("budgetInput"),
    syncBudgetFromCatsBtn: document.getElementById("syncBudgetFromCatsBtn"),
    savingsGoalForm: document.getElementById("savingsGoalForm"),
    savingsGoalInput: document.getElementById("savingsGoalInput"),
    goalProgressLabel: document.getElementById("goalProgressLabel"),
    goalProgressPct: document.getElementById("goalProgressPct"),
    goalProgressBar: document.getElementById("goalProgressBar"),
    categoryBudgetEditor: document.getElementById("categoryBudgetEditor"),

    importCsvBtn: document.getElementById("importCsvBtn"),
    importCsvInput: document.getElementById("importCsvInput"),
    exportCsvBtn: document.getElementById("exportCsvBtn"),
    exportJsonBtn: document.getElementById("exportJsonBtn"),
    printReportBtn: document.getElementById("printReportBtn"),
    resetSampleBtn: document.getElementById("resetSampleBtn"),
    clearAllBtn: document.getElementById("clearAllBtn"),
    auditImportStatus: document.getElementById("auditImportStatus"),
    auditCleanCount: document.getElementById("auditCleanCount"),
    auditIqrFence: document.getElementById("auditIqrFence"),
    auditOutlierCount: document.getElementById("auditOutlierCount"),
    outlierTableBody: document.getElementById("outlierTableBody"),

    txModal: document.getElementById("txModal"),
    txModalTitle: document.getElementById("txModalTitle"),
    closeTxModalBtn: document.getElementById("closeTxModalBtn"),
    cancelTxModalBtn: document.getElementById("cancelTxModalBtn"),
    transactionForm: document.getElementById("transactionForm"),
    txEditId: document.getElementById("txEditId"),
    txType: document.getElementById("txType"),
    txAmount: document.getElementById("txAmount"),
    txCategory: document.getElementById("txCategory"),
    txDate: document.getElementById("txDate"),
    txDescription: document.getElementById("txDescription"),
    formError: document.getElementById("formError"),

    statusToast: document.getElementById("statusToast"),
    statusToastMessage: document.getElementById("statusToastMessage"),
    statusToastAction: document.getElementById("statusToastAction")
  };

  let toastTimer = null;

  function showToast(message, options) {
    const opts = options || {};
    if (toastTimer) {
      clearTimeout(toastTimer);
      toastTimer = null;
    }
    els.statusToastMessage.textContent = message;
    els.statusToast.classList.toggle("toast-error", Boolean(opts.isError));
    els.statusToast.classList.remove("hidden");

    if (opts.actionLabel && typeof opts.onAction === "function") {
      els.statusToastAction.textContent = opts.actionLabel;
      els.statusToastAction.classList.remove("hidden");
      els.statusToastAction.onclick = function () {
        opts.onAction();
        els.statusToast.classList.add("hidden");
      };
    } else {
      els.statusToastAction.classList.add("hidden");
      els.statusToastAction.onclick = null;
    }

    toastTimer = setTimeout(() => {
      els.statusToast.classList.add("hidden");
    }, opts.durationMs || 5500);
  }

  function formatCurrency(val) {
    const num = Number(val) || 0;
    const prefix = num < 0 ? "-₹" : "₹";
    return prefix + Math.abs(num).toLocaleString("en-IN", {
      minimumFractionDigits: 2,
      maximumFractionDigits: 2
    });
  }

  function formatMonthName(ym) {
    const parts = ym.split("-");
    if (parts.length !== 2) return ym;
    const names = [
      "January", "February", "March", "April", "May", "June",
      "July", "August", "September", "October", "November", "December"
    ];
    const idx = parseInt(parts[1], 10) - 1;
    return (names[idx] || parts[1]) + " " + parts[0];
  }

  function getLocalTodayIso() {
    const now = new Date();
    const y = now.getFullYear();
    const m = String(now.getMonth() + 1).padStart(2, "0");
    const d = String(now.getDate()).padStart(2, "0");
    return `${y}-${m}-${d}`;
  }

  function applyTheme(theme) {
    state.theme = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", state.theme);
    els.themeToggleIcon.textContent = state.theme === "dark" ? "☀" : "☾";
    els.themeToggleLabel.textContent = state.theme === "dark" ? "Light Mode" : "Dark Mode";
    try {
      localStorage.setItem(STORAGE_KEYS.theme, state.theme);
    } catch (err) {
      // ignore storage errors
    }
  }

  function loadState() {
    try {
      const urlTheme = new URLSearchParams(window.location.search).get("theme");
      const savedTheme = urlTheme === "dark" || urlTheme === "light"
        ? urlTheme
        : localStorage.getItem(STORAGE_KEYS.theme);
      applyTheme(savedTheme === "dark" ? "dark" : "light");

      const savedTx = localStorage.getItem(STORAGE_KEYS.transactions);
      if (savedTx !== null) {
        const parsed = JSON.parse(savedTx);
        state.transactions = Array.isArray(parsed) ? parsed : defaults.transactions.map((t) => ({ ...t }));
      } else {
        state.transactions = defaults.transactions.map((t) => ({ ...t }));
        saveTransactions();
      }

      const savedBudget = parseFloat(localStorage.getItem(STORAGE_KEYS.budget));
      if (Number.isFinite(savedBudget) && savedBudget > 0) {
        state.monthlyBudget = savedBudget;
      } else {
        state.monthlyBudget = defaults.monthlyBudget;
        saveBudget();
      }

      const savedGoal = parseFloat(localStorage.getItem(STORAGE_KEYS.savingsGoal));
      if (Number.isFinite(savedGoal) && savedGoal > 0) {
        state.savingsGoal = savedGoal;
      } else {
        state.savingsGoal = defaults.savingsGoal || 200000;
      }

      const savedCatBudgets = localStorage.getItem(STORAGE_KEYS.categoryBudgets);
      if (savedCatBudgets) {
        const parsedCats = JSON.parse(savedCatBudgets);
        if (parsedCats && typeof parsedCats === "object") {
          state.categoryBudgets = { ...defaults.categoryBudgets, ...parsedCats };
        }
      }
    } catch (err) {
      state.transactions = defaults.transactions.map((t) => ({ ...t }));
      state.monthlyBudget = defaults.monthlyBudget;
      state.categoryBudgets = { ...defaults.categoryBudgets };
    }
  }

  function saveTransactions() {
    localStorage.setItem(STORAGE_KEYS.transactions, JSON.stringify(state.transactions));
  }

  function saveBudget() {
    localStorage.setItem(STORAGE_KEYS.budget, String(state.monthlyBudget));
  }

  function saveCategoryBudgets() {
    localStorage.setItem(STORAGE_KEYS.categoryBudgets, JSON.stringify(state.categoryBudgets));
  }

  function saveSavingsGoal() {
    localStorage.setItem(STORAGE_KEYS.savingsGoal, String(state.savingsGoal));
  }

  function switchView(viewName) {
    if (!VIEW_META[viewName]) return;
    state.activeView = viewName;
    els.pageTitle.textContent = VIEW_META[viewName].title;
    els.pageSubtitle.textContent = VIEW_META[viewName].subtitle;

    els.navItems.forEach((btn) => {
      const active = btn.getAttribute("data-view") === viewName;
      btn.classList.toggle("active", active);
      if (active) {
        btn.setAttribute("aria-current", "page");
      } else {
        btn.removeAttribute("aria-current");
      }
    });

    Object.keys(VIEW_META).forEach((name) => {
      const sec = document.getElementById("view-" + name);
      if (sec) {
        sec.classList.toggle("hidden", name !== viewName);
        sec.classList.toggle("active", name === viewName);
      }
    });

    closeMobileSidebar();
    if (viewName === "overview") {
      renderCharts();
    }
  }

  function openMobileSidebar() {
    els.sidebar.classList.add("open");
    els.sidebarBackdrop.classList.remove("hidden");
  }

  function closeMobileSidebar() {
    els.sidebar.classList.remove("open");
    els.sidebarBackdrop.classList.add("hidden");
  }

  function getPeriodTransactions() {
    if (state.monthFilter === "all") return state.transactions;
    return state.transactions.filter((t) => t.date.startsWith(state.monthFilter));
  }

  function computeMonthlySeries(transactions) {
    const map = new Map();
    transactions.forEach((t) => {
      const ym = t.date.slice(0, 7);
      if (!map.has(ym)) map.set(ym, { month: ym, income: 0, expense: 0 });
      const row = map.get(ym);
      if (t.type === "Income") row.income += Number(t.amount);
      else row.expense += Number(t.amount);
    });
    return Array.from(map.values()).sort((a, b) => a.month.localeCompare(b.month));
  }

  function computeIqrOutliers(transactions) {
    const expenses = transactions.filter((t) => t.type === "Expense");
    if (!expenses.length) {
      return { q1: 0, q3: 0, iqr: 0, upperCutoff: 0, outliers: [] };
    }
    const sortedAmts = expenses.map((t) => Number(t.amount)).sort((a, b) => a - b);
    const q = (p) => {
      const idx = p * (sortedAmts.length - 1);
      const lo = Math.floor(idx);
      const hi = Math.ceil(idx);
      return sortedAmts[lo] * (1 - (idx - lo)) + sortedAmts[hi] * (idx - lo);
    };
    const q1 = q(0.25);
    const q3 = q(0.75);
    const iqr = q3 - q1;
    const upperCutoff = q3 + 1.5 * iqr;
    const outliers = expenses
      .filter((t) => Number(t.amount) > upperCutoff)
      .sort((a, b) => Number(b.amount) - Number(a.amount));
    return { q1, q3, iqr, upperCutoff, outliers };
  }

  function computeHealthAndForecast(monthlySeries, periodTx, activeMonthCount) {
    let totalInc = 0;
    let totalExp = 0;
    const catTotals = new Map();
    periodTx.forEach((t) => {
      if (t.type === "Income") totalInc += Number(t.amount);
      else {
        totalExp += Number(t.amount);
        catTotals.set(t.category, (catTotals.get(t.category) || 0) + Number(t.amount));
      }
    });

    if (!monthlySeries.length) {
      return { score: 0, grade: "N/A", forecast: 0, trend: "No Data" };
    }

    const savingsRate = totalInc > 0 ? ((totalInc - totalExp) / totalInc) * 100 : 0;
    const savingsPts = Math.max(0, Math.min(35, (savingsRate / 40) * 35));

    const monthScores = monthlySeries.map((m) => {
      const util = state.monthlyBudget > 0 ? (m.expense / state.monthlyBudget) * 100 : 0;
      if (m.expense <= state.monthlyBudget * 0.8) return 1.0;
      if (m.expense <= state.monthlyBudget) return 0.75;
      return Math.max(0, 1.0 - (util - 100) / 50);
    });
    const budgetPts = (monthScores.reduce((a, b) => a + b, 0) / monthScores.length) * 30;

    const budgetedCats = Object.keys(state.categoryBudgets);
    let catOk = 0;
    budgetedCats.forEach((cat) => {
      const cap = (state.categoryBudgets[cat] || 0) * Math.max(1, activeMonthCount);
      const spent = catTotals.get(cat) || 0;
      if (cap <= 0 || spent <= cap) catOk += 1;
    });
    const catPts = budgetedCats.length ? (catOk / budgetedCats.length) * 20 : 20;

    const expMean = monthlySeries.reduce((s, m) => s + m.expense, 0) / monthlySeries.length;
    const variance = monthlySeries.reduce((s, m) => s + Math.pow(m.expense - expMean, 2), 0) / monthlySeries.length;
    const cv = expMean > 0 ? Math.sqrt(variance) / expMean : 0;
    const stabilityPts = Math.max(0, Math.min(15, 15 * (1 - cv)));

    const score = Math.round((savingsPts + budgetPts + catPts + stabilityPts) * 100) / 100;
    const grade = score >= 90 ? "A+" : score >= 80 ? "A" : score >= 70 ? "B" : score >= 60 ? "C" : "D";

    const vals = monthlySeries.map((m) => m.expense);
    let forecast = vals[vals.length - 1];
    let trend = "Stable";
    if (vals.length >= 3) {
      const n = vals.length;
      forecast = 0.2 * vals[n - 3] + 0.3 * vals[n - 2] + 0.5 * vals[n - 1];
      const delta = vals[n - 1] - vals[n - 3];
      trend = delta > 1500 ? "Upward" : delta < -1500 ? "Downward" : "Stable";
    } else if (vals.length === 2) {
      forecast = 0.4 * vals[0] + 0.6 * vals[1];
    }

    return { score, grade, forecast: Math.round(forecast), trend };
  }

  function populateFilterDropdowns() {
    const months = Array.from(new Set(state.transactions.map((t) => t.date.slice(0, 7)))).sort();
    const prevMonth = state.monthFilter;
    els.monthFilter.innerHTML = '<option value="all">All Months (' + months.length + ')</option>';
    months.forEach((ym) => {
      const opt = document.createElement("option");
      opt.value = ym;
      opt.textContent = formatMonthName(ym);
      els.monthFilter.appendChild(opt);
    });
    state.monthFilter = months.includes(prevMonth) || prevMonth === "all" ? prevMonth : "all";
    els.monthFilter.value = state.monthFilter;

    const allCats = Array.from(
      new Set([
        ...defaults.categories.Expense,
        ...defaults.categories.Income,
        ...state.transactions.map((t) => t.category)
      ])
    ).sort();
    const prevCat = state.categoryFilter;
    els.categoryFilter.innerHTML = '<option value="all">All Categories</option>';
    allCats.forEach((c) => {
      const opt = document.createElement("option");
      opt.value = c;
      opt.textContent = c;
      els.categoryFilter.appendChild(opt);
    });
    state.categoryFilter = allCats.includes(prevCat) || prevCat === "all" ? prevCat : "all";
    els.categoryFilter.value = state.categoryFilter;

    els.navTxCount.textContent = String(state.transactions.length);
  }

  function renderKPIsAndAlert() {
    const periodTx = getPeriodTransactions();
    const allMonthly = computeMonthlySeries(state.transactions);
    const periodMonthly = state.monthFilter === "all" ? allMonthly : computeMonthlySeries(periodTx);
    const activeMonthsCount = Math.max(1, periodMonthly.length || 1);

    let totalInc = 0;
    let totalExp = 0;
    let incCount = 0;
    let expCount = 0;
    periodTx.forEach((t) => {
      if (t.type === "Income") {
        totalInc += Number(t.amount);
        incCount += 1;
      } else {
        totalExp += Number(t.amount);
        expCount += 1;
      }
    });

    const savings = totalInc - totalExp;
    const savingsRate = totalInc > 0 ? (savings / totalInc) * 100 : 0;
    const avgTicket = expCount > 0 ? totalExp / expCount : 0;

    els.totalIncomeValue.textContent = formatCurrency(totalInc);
    els.totalIncomeMeta.textContent = incCount + (incCount === 1 ? " inflow entry" : " inflow entries");

    els.totalExpensesValue.textContent = formatCurrency(totalExp);
    els.totalExpensesMeta.textContent = expCount + " entries · Avg " + formatCurrency(avgTicket);

    els.totalSavingsValue.textContent = formatCurrency(savings);
    els.totalSavingsValue.classList.toggle("negative", savings < 0);
    els.savingsRateBadge.textContent = savingsRate.toFixed(1) + "%";
    els.savingsRateBadge.className = "kpi-chip " + (savings >= 0 ? "chip-teal" : "chip-rose");
    els.totalSavingsMeta.textContent = state.monthFilter === "all"
      ? "Cumulative surplus across " + activeMonthsCount + " months"
      : "Net surplus for " + formatMonthName(state.monthFilter);

    els.monthlyBudgetValue.textContent = formatCurrency(state.monthlyBudget);
    els.budgetInput.value = state.monthlyBudget;
    els.savingsGoalInput.value = state.savingsGoal;

    const health = computeHealthAndForecast(allMonthly, periodTx, activeMonthsCount);
    els.healthScoreValue.textContent = health.score.toFixed(1) + " / 100";
    els.healthGradeBadge.textContent = "Grade " + health.grade;
    els.forecastMeta.textContent = "Next-mo est: " + formatCurrency(health.forecast) + " (" + health.trend + ")";

    // Smart Alert evaluation
    els.budgetAlert.classList.remove("hidden", "status-warning", "status-exceeded");
    if (state.transactions.length === 0) {
      els.budgetAlert.classList.add("hidden");
      els.budgetStatusTag.textContent = "No Data";
      els.budgetStatusTag.className = "kpi-chip chip-indigo";
      els.monthlyBudgetMeta.textContent = "Add transactions to track budget";
      return;
    }

    if (state.monthFilter === "all") {
      const periodCap = state.monthlyBudget * activeMonthsCount;
      const periodUtil = periodCap > 0 ? (totalExp / periodCap) * 100 : 0;
      const overMonths = allMonthly.filter((m) => m.expense > state.monthlyBudget);
      const nearMonths = allMonthly.filter((m) => m.expense <= state.monthlyBudget && m.expense >= state.monthlyBudget * 0.8);
      const okMonths = allMonthly.filter((m) => m.expense < state.monthlyBudget * 0.8);

      els.budgetProgressBar.style.width = Math.min(periodUtil, 100).toFixed(1) + "%";
      els.budgetProgressText.textContent = periodUtil.toFixed(1) + "% period used";
      els.monthlyBudgetMeta.textContent = overMonths.length + " over · " + nearMonths.length + " near · " + okMonths.length + " on track";

      if (overMonths.length > 0) {
        els.budgetAlert.classList.add("status-exceeded");
        els.budgetAlertBadge.textContent = "PERIOD ALERT";
        els.budgetStatusTag.textContent = overMonths.length + " Over Limit";
        els.budgetStatusTag.className = "kpi-chip chip-rose";
        els.budgetAlertMessage.textContent =
          overMonths.length + " of " + activeMonthsCount + " months exceeded ₹" +
          state.monthlyBudget.toLocaleString("en-IN") + " (" +
          overMonths.map((m) => formatMonthName(m.month)).join(", ") + "); " +
          nearMonths.length + " near limit (>=80%).";
      } else if (nearMonths.length > 0) {
        els.budgetAlert.classList.add("status-warning");
        els.budgetAlertBadge.textContent = "NEAR LIMIT";
        els.budgetStatusTag.textContent = "Caution";
        els.budgetStatusTag.className = "kpi-chip chip-amber";
        els.budgetAlertMessage.textContent =
          "No months exceeded budget, though " + nearMonths.length + " month(s) reached >=80% utilization.";
      } else {
        els.budgetAlertBadge.textContent = "WITHIN BUDGET";
        els.budgetStatusTag.textContent = "All On Track";
        els.budgetStatusTag.className = "kpi-chip chip-teal";
        els.budgetAlertMessage.textContent =
          "All " + activeMonthsCount + " months remained comfortably within the " + formatCurrency(state.monthlyBudget) + " monthly budget.";
      }
    } else {
      const util = state.monthlyBudget > 0 ? (totalExp / state.monthlyBudget) * 100 : 0;
      els.budgetProgressBar.style.width = Math.min(util, 100).toFixed(1) + "%";
      els.budgetProgressText.textContent = util.toFixed(1) + "% used";
      els.monthlyBudgetMeta.textContent = formatMonthName(state.monthFilter) + ": " + formatCurrency(totalExp) + " spent";

      if (totalExp > state.monthlyBudget) {
        els.budgetAlert.classList.add("status-exceeded");
        els.budgetAlertBadge.textContent = "BUDGET EXCEEDED";
        els.budgetStatusTag.textContent = "Exceeded";
        els.budgetStatusTag.className = "kpi-chip chip-rose";
        els.budgetAlertMessage.textContent =
          formatMonthName(state.monthFilter) + " expenses (" + formatCurrency(totalExp) +
          ") exceeded your monthly limit by " + formatCurrency(totalExp - state.monthlyBudget) + ".";
      } else if (util >= 80) {
        els.budgetAlert.classList.add("status-warning");
        els.budgetAlertBadge.textContent = "NEAR LIMIT";
        els.budgetStatusTag.textContent = "Near Limit";
        els.budgetStatusTag.className = "kpi-chip chip-amber";
        els.budgetAlertMessage.textContent =
          formatMonthName(state.monthFilter) + " reached " + util.toFixed(1) + "% of budget. " +
          formatCurrency(state.monthlyBudget - totalExp) + " remaining.";
      } else {
        els.budgetAlertBadge.textContent = "WITHIN BUDGET";
        els.budgetStatusTag.textContent = "On Track";
        els.budgetStatusTag.className = "kpi-chip chip-teal";
        els.budgetAlertMessage.textContent =
          formatMonthName(state.monthFilter) + " is well within budget (" + formatCurrency(state.monthlyBudget - totalExp) + " remaining).";
      }
    }
  }

  function renderCategoryBulletsAndInsights() {
    const periodTx = getPeriodTransactions();
    const allMonthly = computeMonthlySeries(state.transactions);
    const activeMonths = state.monthFilter === "all" ? Math.max(1, allMonthly.length) : 1;
    els.catBudgetSubtitle.textContent = state.monthFilter === "all"
      ? "Cumulative spend vs. " + activeMonths + "-month category caps"
      : "Spend vs. monthly cap for " + formatMonthName(state.monthFilter);

    const catMap = new Map();
    let totalExp = 0;
    periodTx.filter((t) => t.type === "Expense").forEach((t) => {
      totalExp += Number(t.amount);
      catMap.set(t.category, (catMap.get(t.category) || 0) + Number(t.amount));
    });

    const allCats = Array.from(new Set([...Object.keys(state.categoryBudgets), ...catMap.keys()]));
    const rows = allCats
      .map((cat) => {
        const spent = catMap.get(cat) || 0;
        const cap = (state.categoryBudgets[cat] || 0) * activeMonths;
        const pct = cap > 0 ? (spent / cap) * 100 : 0;
        return { cat, spent, cap, pct };
      })
      .sort((a, b) => b.pct - a.pct || b.spent - a.spent);

    els.categoryBulletList.textContent = "";
    rows.forEach((item) => {
      const wrap = document.createElement("div");
      wrap.className = "bullet-item";

      const top = document.createElement("div");
      top.className = "bullet-top";
      const nameEl = document.createElement("strong");
      nameEl.textContent = item.cat;
      const valEl = document.createElement("span");
      valEl.textContent = item.cap > 0
        ? formatCurrency(item.spent) + " / " + formatCurrency(item.cap) + " (" + item.pct.toFixed(0) + "%)"
        : formatCurrency(item.spent);
      top.appendChild(nameEl);
      top.appendChild(valEl);

      const track = document.createElement("div");
      track.className = "bullet-track";
      const fill = document.createElement("div");
      fill.className = "bullet-fill" + (item.pct > 100 ? " over" : item.pct >= 80 ? " near" : "");
      fill.style.width = Math.min(item.pct, 100).toFixed(1) + "%";
      track.appendChild(fill);

      wrap.appendChild(top);
      wrap.appendChild(track);
      els.categoryBulletList.appendChild(wrap);
    });

    // Insights list
    const iqrInfo = computeIqrOutliers(periodTx);
    const health = computeHealthAndForecast(allMonthly, periodTx, activeMonths);
    const topCat = Array.from(catMap.entries()).sort((a, b) => b[1] - a[1])[0];
    const overCat = rows.find((r) => r.cap > 0 && r.spent > r.cap);
    const bestSavingMonth = [...allMonthly].sort((a, b) => (b.income - b.expense) - (a.income - a.expense))[0];

    els.smartInsightsList.textContent = "";
    const insights = [];
    if (topCat && totalExp > 0) {
      insights.push({
        label: "Top Spend Driver: ",
        detail: `${topCat[0]} accounts for ${((topCat[1] / totalExp) * 100).toFixed(1)}% (${formatCurrency(topCat[1])}) of expenses.`
      });
    }
    if (overCat) {
      insights.push({
        label: "Category Overrun: ",
        detail: `${overCat.cat} exceeded its period cap by ${formatCurrency(overCat.spent - overCat.cap)} (${overCat.pct.toFixed(1)}%).`
      });
    } else {
      insights.push({
        label: "Category Caps: ",
        detail: "Every expense category is within its allocated cap for this view."
      });
    }
    if (bestSavingMonth) {
      insights.push({
        label: "Peak Surplus Month: ",
        detail: `${formatMonthName(bestSavingMonth.month)} generated ${formatCurrency(bestSavingMonth.income - bestSavingMonth.expense)} net savings.`
      });
    }
    insights.push({
      label: "Tukey 1.5x IQR Audit: ",
      detail: `${iqrInfo.outliers.length} expense record(s) flagged above ${formatCurrency(iqrInfo.upperCutoff)}; next-mo forecast ${formatCurrency(health.forecast)}.`
    });

    insights.forEach((ins) => {
      const li = document.createElement("li");
      const b = document.createElement("strong");
      b.textContent = ins.label;
      li.appendChild(b);
      li.appendChild(document.createTextNode(ins.detail));
      els.smartInsightsList.appendChild(li);
    });
  }

  function renderCharts() {
    if (state.activeView !== "overview") return;
    const allMonthly = computeMonthlySeries(state.transactions);
    const periodTx = getPeriodTransactions();
    const activeMonths = state.monthFilter === "all" ? Math.max(1, allMonthly.length) : 1;

    window.DashboardCharts.renderCashflowBarChart(
      els.cashflowBarChart,
      els.cashflowTooltip,
      allMonthly,
      state.monthlyBudget
    );

    window.DashboardCharts.renderSavingsTrendChart(
      els.savingsTrendChart,
      els.savingsTooltip,
      allMonthly
    );

    const catMap = new Map();
    periodTx.filter((t) => t.type === "Expense").forEach((t) => {
      catMap.set(t.category, (catMap.get(t.category) || 0) + Number(t.amount));
    });
    const catData = Array.from(catMap.entries())
      .map(([category, total]) => ({ category, total }))
      .sort((a, b) => b.total - a.total);

    els.pieChartSubtitle.textContent = state.monthFilter === "all"
      ? "Click any category to filter the Ledger"
      : "Spending mix for " + formatMonthName(state.monthFilter);

    window.DashboardCharts.renderCategoryPieChart(
      els.categoryPieChart,
      els.pieChartTooltip,
      els.categoryLegend,
      catData,
      (clickedCat) => {
        state.categoryFilter = clickedCat;
        els.categoryFilter.value = clickedCat;
        state.currentPage = 1;
        switchView("ledger");
        renderTable();
      }
    );

    const health = computeHealthAndForecast(allMonthly, periodTx, activeMonths);
    window.DashboardCharts.renderHealthGaugeChart(els.healthGaugeChart, health.score, health.grade);
  }

  function getFilteredSortedTransactions() {
    const q = state.searchQuery.trim().toLowerCase();
    const filtered = getPeriodTransactions().filter((t) => {
      if (state.typeFilter !== "all" && t.type !== state.typeFilter) return false;
      if (state.categoryFilter !== "all" && t.category !== state.categoryFilter) return false;
      if (q && !t.description.toLowerCase().includes(q) && !t.category.toLowerCase().includes(q) && !t.id.toLowerCase().includes(q)) {
        return false;
      }
      return true;
    });

    const dir = state.sortDir === "asc" ? 1 : -1;
    return filtered.sort((a, b) => {
      if (state.sortKey === "amount") {
        return (Number(a.amount) - Number(b.amount)) * dir;
      }
      const va = String(a[state.sortKey] || "");
      const vb = String(b[state.sortKey] || "");
      if (va === vb) return b.id.localeCompare(a.id);
      return va.localeCompare(vb) * dir;
    });
  }

  function renderTable() {
    const rows = getFilteredSortedTransactions();
    let fltIn = 0;
    let fltOut = 0;
    rows.forEach((r) => {
      if (r.type === "Income") fltIn += Number(r.amount);
      else fltOut += Number(r.amount);
    });
    els.fltInflow.textContent = formatCurrency(fltIn);
    els.fltOutflow.textContent = formatCurrency(fltOut);
    els.fltNet.textContent = formatCurrency(fltIn - fltOut);

    els.historyCountText.textContent = `Showing ${rows.length} of ${state.transactions.length} total records`;

    const size = state.pageSize === "all" ? Math.max(1, rows.length) : Number(state.pageSize);
    const totalPages = Math.max(1, Math.ceil(rows.length / size));
    state.currentPage = Math.min(Math.max(1, state.currentPage), totalPages);

    const start = (state.currentPage - 1) * size;
    const pageRows = state.pageSize === "all" ? rows : rows.slice(start, start + size);

    els.transactionTableBody.textContent = "";
    if (!rows.length) {
      els.emptyState.classList.remove("hidden");
      els.paginationInfo.textContent = "Page 0 of 0";
      els.prevPageBtn.disabled = true;
      els.nextPageBtn.disabled = true;
      return;
    }

    els.emptyState.classList.add("hidden");
    els.paginationInfo.textContent = `Page ${state.currentPage} of ${totalPages} (${rows.length} rows)`;
    els.prevPageBtn.disabled = state.currentPage <= 1;
    els.nextPageBtn.disabled = state.currentPage >= totalPages;

    pageRows.forEach((tx) => {
      const tr = document.createElement("tr");

      const tdId = document.createElement("td");
      tdId.textContent = tx.id;

      const tdDate = document.createElement("td");
      tdDate.textContent = tx.date;

      const tdDesc = document.createElement("td");
      tdDesc.textContent = tx.description;

      const tdCat = document.createElement("td");
      tdCat.textContent = tx.category;

      const tdType = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = tx.type === "Income" ? "badge-income" : "badge-expense";
      badge.textContent = tx.isRefund === 1 ? "Income (Refund)" : tx.type;
      tdType.appendChild(badge);

      const tdAmt = document.createElement("td");
      tdAmt.className = "text-right " + (tx.type === "Income" ? "amt-income" : "amt-expense");
      tdAmt.textContent = (tx.type === "Income" ? "+" : "-") + formatCurrency(tx.amount);

      const tdActions = document.createElement("td");
      tdActions.className = "text-center";
      const group = document.createElement("div");
      group.className = "action-group";

      const editBtn = document.createElement("button");
      editBtn.type = "button";
      editBtn.className = "btn-table";
      editBtn.textContent = "Edit";
      editBtn.setAttribute("data-action", "edit");
      editBtn.setAttribute("data-id", tx.id);

      const delBtn = document.createElement("button");
      delBtn.type = "button";
      delBtn.className = "btn-table btn-table-del";
      delBtn.textContent = "Delete";
      delBtn.setAttribute("data-action", "delete");
      delBtn.setAttribute("data-id", tx.id);

      group.appendChild(editBtn);
      group.appendChild(delBtn);
      tdActions.appendChild(group);

      tr.appendChild(tdId);
      tr.appendChild(tdDate);
      tr.appendChild(tdDesc);
      tr.appendChild(tdCat);
      tr.appendChild(tdType);
      tr.appendChild(tdAmt);
      tr.appendChild(tdActions);
      els.transactionTableBody.appendChild(tr);
    });
  }

  function renderBudgetsAndGoals() {
    let cumSavings = 0;
    state.transactions.forEach((t) => {
      cumSavings += t.type === "Income" ? Number(t.amount) : -Number(t.amount);
    });
    const pct = state.savingsGoal > 0 ? Math.max(0, (cumSavings / state.savingsGoal) * 100) : 0;
    els.goalProgressLabel.textContent = `${formatCurrency(cumSavings)} of ${formatCurrency(state.savingsGoal)}`;
    els.goalProgressPct.textContent = pct.toFixed(1) + "%";
    els.goalProgressBar.style.width = Math.min(pct, 100).toFixed(1) + "%";

    const periodTx = getPeriodTransactions();
    const allMonthly = computeMonthlySeries(state.transactions);
    const activeMonths = state.monthFilter === "all" ? Math.max(1, allMonthly.length) : 1;

    const spentByCat = new Map();
    periodTx.filter((t) => t.type === "Expense").forEach((t) => {
      spentByCat.set(t.category, (spentByCat.get(t.category) || 0) + Number(t.amount));
    });

    els.categoryBudgetEditor.textContent = "";
    defaults.categories.Expense.forEach((cat) => {
      const cap = state.categoryBudgets[cat] || 0;
      const periodCap = cap * activeMonths;
      const spent = spentByCat.get(cat) || 0;
      const util = periodCap > 0 ? (spent / periodCap) * 100 : 0;

      const card = document.createElement("div");
      card.className = "cat-budget-card";

      const head = document.createElement("div");
      head.className = "cat-budget-head";
      const title = document.createElement("strong");
      title.textContent = cat;
      const chip = document.createElement("span");
      chip.className = "kpi-chip " + (util > 100 ? "chip-rose" : util >= 80 ? "chip-amber" : "chip-teal");
      chip.textContent = util.toFixed(0) + "%";
      head.appendChild(title);
      head.appendChild(chip);

      const meta = document.createElement("span");
      meta.className = "panel-sub";
      meta.textContent = `Spent ${formatCurrency(spent)} vs ${formatCurrency(periodCap)} cap`;

      const row = document.createElement("div");
      row.className = "cat-budget-inputs";
      const inp = document.createElement("input");
      inp.type = "number";
      inp.min = "1";
      inp.step = "any";
      inp.value = String(cap);
      inp.setAttribute("aria-label", cat + " monthly cap");
      const saveBtn = document.createElement("button");
      saveBtn.type = "button";
      saveBtn.className = "btn btn-outline btn-sm";
      saveBtn.textContent = "Set";
      saveBtn.addEventListener("click", () => {
        const val = parseFloat(inp.value);
        if (!Number.isFinite(val) || val <= 0) {
          inp.value = String(cap);
          showToast("Enter a positive category budget cap.", { isError: true });
          return;
        }
        state.categoryBudgets[cat] = Math.round(val * 100) / 100;
        saveCategoryBudgets();
        renderAll();
        showToast(`Updated ${cat} monthly cap to ${formatCurrency(state.categoryBudgets[cat])}.`);
      });

      row.appendChild(inp);
      row.appendChild(saveBtn);
      card.appendChild(head);
      card.appendChild(meta);
      card.appendChild(row);
      els.categoryBudgetEditor.appendChild(card);
    });
  }

  function renderDataLab() {
    const iqrInfo = computeIqrOutliers(state.transactions);
    els.auditImportStatus.textContent = state.lastImportSummary;
    els.auditCleanCount.textContent = String(state.transactions.length);
    els.auditIqrFence.textContent = formatCurrency(iqrInfo.upperCutoff);
    els.auditOutlierCount.textContent = String(iqrInfo.outliers.length);

    els.outlierTableBody.textContent = "";
    if (!iqrInfo.outliers.length) {
      const tr = document.createElement("tr");
      const td = document.createElement("td");
      td.colSpan = 5;
      td.className = "text-center";
      td.textContent = "No expense records exceed the Tukey 1.5x IQR upper fence.";
      tr.appendChild(td);
      els.outlierTableBody.appendChild(tr);
      return;
    }

    iqrInfo.outliers.forEach((o) => {
      const tr = document.createElement("tr");
      [o.id, o.date, o.category, o.description].forEach((val) => {
        const td = document.createElement("td");
        td.textContent = val;
        tr.appendChild(td);
      });
      const tdAmt = document.createElement("td");
      tdAmt.className = "text-right amt-expense";
      tdAmt.textContent = formatCurrency(o.amount);
      tr.appendChild(tdAmt);
      els.outlierTableBody.appendChild(tr);
    });
  }

  function renderAll() {
    populateFilterDropdowns();
    renderKPIsAndAlert();
    renderCategoryBulletsAndInsights();
    renderCharts();
    renderTable();
    renderBudgetsAndGoals();
    renderDataLab();
  }

  function populateModalCategories(selectedCat) {
    const type = els.txType.value;
    const list = defaults.categories[type] || [];
    els.txCategory.innerHTML = "";
    list.forEach((cat) => {
      const opt = document.createElement("option");
      opt.value = cat;
      opt.textContent = cat;
      els.txCategory.appendChild(opt);
    });
    if (selectedCat && list.includes(selectedCat)) {
      els.txCategory.value = selectedCat;
    }
  }

  function openTransactionModal(txToEdit) {
    els.formError.textContent = "";
    els.formError.classList.add("hidden");
    if (txToEdit) {
      els.txModalTitle.textContent = "Edit Transaction (" + txToEdit.id + ")";
      els.txEditId.value = txToEdit.id;
      els.txType.value = txToEdit.type;
      populateModalCategories(txToEdit.category);
      els.txAmount.value = txToEdit.amount;
      els.txDate.value = txToEdit.date;
      els.txDescription.value = txToEdit.description;
    } else {
      els.txModalTitle.textContent = "Add Transaction";
      els.txEditId.value = "";
      els.txType.value = "Expense";
      populateModalCategories();
      els.txAmount.value = "";
      els.txDate.value = getLocalTodayIso();
      els.txDescription.value = "";
    }
    els.txModal.classList.remove("hidden");
    els.txAmount.focus();
  }

  function closeTransactionModal() {
    els.txModal.classList.add("hidden");
  }

  function showFormError(msg) {
    if (!msg) {
      els.formError.textContent = "";
      els.formError.classList.add("hidden");
      return;
    }
    els.formError.textContent = msg;
    els.formError.classList.remove("hidden");
  }

  function handleSaveTransaction(e) {
    e.preventDefault();
    showFormError("");

    const editId = els.txEditId.value.trim();
    const type = els.txType.value;
    const amount = parseFloat(els.txAmount.value);
    const category = els.txCategory.value;
    const date = els.txDate.value;
    const description = els.txDescription.value.trim();

    if (!Number.isFinite(amount) || amount <= 0) {
      showFormError("Please enter a positive numeric amount.");
      return;
    }
    if (!category || !date || !description) {
      showFormError("Please complete category, date, and description.");
      return;
    }

    const rounded = Math.round(amount * 100) / 100;
    if (editId) {
      const idx = state.transactions.findIndex((t) => t.id === editId);
      if (idx !== -1) {
        state.transactions[idx] = { id: editId, date, type, category, description, amount: rounded };
        saveTransactions();
        closeTransactionModal();
        renderAll();
        showToast(`Updated ${editId} (${formatCurrency(rounded)}).`);
      }
    } else {
      const newTx = {
        id: "TX-" + Date.now(),
        date,
        type,
        category,
        description,
        amount: rounded
      };
      state.transactions.push(newTx);
      saveTransactions();
      closeTransactionModal();
      renderAll();
      showToast(`Added ${type.toLowerCase()} (${formatCurrency(rounded)}).`);
    }
  }

  function handleDeleteTransaction(id) {
    const idx = state.transactions.findIndex((t) => t.id === id);
    if (idx === -1) return;
    const removed = state.transactions[idx];
    state.transactions = state.transactions.filter((t) => t.id !== id);
    saveTransactions();
    renderAll();
    showToast(`Deleted "${removed.description}".`, {
      actionLabel: "Undo",
      onAction: () => {
        state.transactions.splice(idx, 0, removed);
        saveTransactions();
        renderAll();
      }
    });
  }

  const CANONICAL_CATEGORIES = {
    "housing & rent": "Housing & Rent",
    "food & dining": "Food & Dining",
    "transportation": "Transportation",
    "utilities & bills": "Utilities & Bills",
    "shopping": "Shopping",
    "entertainment": "Entertainment",
    "healthcare": "Healthcare",
    "education": "Education",
    "salary": "Salary",
    "freelance": "Freelance",
    "investment": "Investment",
    "other income": "Other Income"
  };

  const KEYWORD_RULES = [
    ["rent", "Housing & Rent"], ["apartment", "Housing & Rent"],
    ["grocer", "Food & Dining"], ["tiffin", "Food & Dining"], ["bistro", "Food & Dining"],
    ["bakery", "Food & Dining"], ["meal", "Food & Dining"], ["dinner", "Food & Dining"],
    ["lunch", "Food & Dining"], ["brunch", "Food & Dining"],
    ["metro", "Transportation"], ["fuel", "Transportation"], ["cab", "Transportation"],
    ["train", "Transportation"], ["flight", "Transportation"], ["shuttle", "Transportation"], ["bus", "Transportation"],
    ["electricity", "Utilities & Bills"], ["internet", "Utilities & Bills"], ["broadband", "Utilities & Bills"],
    ["water", "Utilities & Bills"], ["mobile", "Utilities & Bills"],
    ["pharmacy", "Healthcare"], ["apollo", "Healthcare"], ["dental", "Healthcare"],
    ["clinic", "Healthcare"], ["physiotherapy", "Healthcare"], ["medicine", "Healthcare"], ["blood", "Healthcare"],
    ["course", "Education"], ["book", "Education"], ["workshop", "Education"],
    ["certification", "Education"], ["exam", "Education"], ["semester", "Education"],
    ["cinema", "Entertainment"], ["multiplex", "Entertainment"], ["movie", "Entertainment"],
    ["concert", "Entertainment"], ["standup", "Entertainment"], ["theatre", "Entertainment"], ["streaming", "Entertainment"],
    ["salary", "Salary"], ["freelance", "Freelance"], ["audit", "Freelance"],
    ["consulting", "Freelance"], ["prototype", "Freelance"],
    ["dividend", "Investment"], ["interest", "Investment"],
    ["refund", "Other Income"], ["cashback", "Other Income"], ["bonus", "Other Income"]
  ];

  function parseFlexibleDate(raw) {
    const t = String(raw || "").trim();
    if (/^\d{4}-\d{2}-\d{2}$/.test(t)) return t;
    const m = t.match(/^(\d{2})[\/-](\d{2})[\/-](\d{4})$/);
    if (m) {
      const dd = parseInt(m[1], 10);
      const mm = parseInt(m[2], 10);
      const yyyy = parseInt(m[3], 10);
      if (mm >= 1 && mm <= 12 && dd >= 1 && dd <= 31) {
        return `${yyyy}-${String(mm).padStart(2, "0")}-${String(dd).padStart(2, "0")}`;
      }
    }
    return null;
  }

  function inferCategory(desc, txType) {
    const low = String(desc || "").toLowerCase();
    for (let i = 0; i < KEYWORD_RULES.length; i++) {
      if (low.includes(KEYWORD_RULES[i][0])) return KEYWORD_RULES[i][1];
    }
    return txType === "Income" ? "Other Income" : "Shopping";
  }

  function normalizeCategory(rawCat, desc, txType) {
    const trimmed = String(rawCat || "").trim().replace(/\s+/g, " ");
    if (!trimmed) return inferCategory(desc, txType);
    const low = trimmed.toLowerCase();
    if (CANONICAL_CATEGORIES[low]) return CANONICAL_CATEGORIES[low];
    return low.replace(/\b\w/g, (ch) => ch.toUpperCase());
  }

  function parseCsvRows(text) {
    const rows = [];
    let currentRow = [];
    let currentCell = "";
    let inQuotes = false;
    const normalized = text.replace(/^\uFEFF/, "");

    for (let i = 0; i < normalized.length; i++) {
      const ch = normalized[i];
      const next = normalized[i + 1];
      if (inQuotes) {
        if (ch === '"' && next === '"') {
          currentCell += '"';
          i += 1;
        } else if (ch === '"') {
          inQuotes = false;
        } else {
          currentCell += ch;
        }
      } else if (ch === '"') {
        inQuotes = true;
      } else if (ch === ",") {
        currentRow.push(currentCell);
        currentCell = "";
      } else if (ch === "\r" && next === "\n") {
        currentRow.push(currentCell);
        rows.push(currentRow);
        currentRow = [];
        currentCell = "";
        i += 1;
      } else if (ch === "\n" || ch === "\r") {
        currentRow.push(currentCell);
        rows.push(currentRow);
        currentRow = [];
        currentCell = "";
      } else {
        currentCell += ch;
      }
    }
    if (currentCell.length > 0 || currentRow.length > 0) {
      currentRow.push(currentCell);
      rows.push(currentRow);
    }
    return rows.filter((r) => r.some((cell) => cell.trim() !== ""));
  }

  function handleImportCsvText(csvText) {
    const parsed = parseCsvRows(csvText);
    if (parsed.length < 2) {
      showToast("CSV file is empty or has no data rows.", { isError: true });
      return;
    }

    const headers = parsed[0].map((h) => h.trim().toLowerCase());
    const idxId = headers.indexOf("transaction_id");
    const idxDate = headers.indexOf("date");
    const idxType = headers.indexOf("type");
    const idxCategory = headers.indexOf("category");
    const idxPaymentMode = headers.indexOf("payment_mode");
    const idxIsRefund = headers.indexOf("is_refund");
    const idxDescription = headers.indexOf("description");
    const idxAmount = headers.indexOf("amount");

    if (idxDate === -1 || idxType === -1 || idxAmount === -1) {
      showToast("CSV must include date, type, and amount columns.", { isError: true });
      return;
    }

    const existingIds = new Set(state.transactions.map((t) => t.id));
    const existingKeys = new Set(
      state.transactions.map((t) => `${t.date}|${t.type}|${t.category}|${t.description}|${Number(t.amount).toFixed(2)}`)
    );

    let added = 0;
    let dropped = 0;
    let dupes = 0;
    let imputed = 0;
    let autoIdx = 1;

    for (let r = 1; r < parsed.length; r++) {
      const cols = parsed[r];
      const dateStr = parseFlexibleDate(cols[idxDate]);
      const amtStr = String(cols[idxAmount] || "").replace(/\b(?:INR|RS)\b\.?/gi, "").replace(/[₹$,\s]/g, "");
      const amount = parseFloat(amtStr);

      if (!dateStr || !Number.isFinite(amount) || amount <= 0) {
        dropped += 1;
        continue;
      }

      const description = idxDescription !== -1 && (cols[idxDescription] || "").trim()
        ? cols[idxDescription].trim()
        : "Miscellaneous Transaction";

      const rawType = String(cols[idxType] || "").trim().toLowerCase();
      let type = "Expense";
      let isRefund = idxIsRefund !== -1 && Number(cols[idxIsRefund]) === 1 ? 1 : 0;
      if (rawType === "refund") {
        type = "Income";
        isRefund = 1;
      } else if (rawType === "income" || rawType === "credit") {
        type = "Income";
      } else if (rawType !== "expense") {
        const guess = inferCategory(description, "Expense");
        type = defaults.categories.Income.includes(guess) ? "Income" : "Expense";
      }

      const rawCat = idxCategory !== -1 ? cols[idxCategory] : "";
      if (!String(rawCat || "").trim()) imputed += 1;
      const category = isRefund === 1 ? "Other Income" : normalizeCategory(rawCat, description, type);
      const paymentMode = idxPaymentMode !== -1 && String(cols[idxPaymentMode] || "").trim()
        ? String(cols[idxPaymentMode]).trim()
        : (type === "Income" ? "Bank Transfer" : "UPI");

      let txId = idxId !== -1 ? (cols[idxId] || "").trim() : "";
      if (!txId) {
        while (existingIds.has("TX-AUTO-" + String(autoIdx).padStart(4, "0"))) autoIdx += 1;
        txId = "TX-AUTO-" + String(autoIdx).padStart(4, "0");
        autoIdx += 1;
      }

      const roundedAmt = Math.round(amount * 100) / 100;
      const compositeKey = `${dateStr}|${type}|${category}|${description}|${roundedAmt.toFixed(2)}`;
      if (existingIds.has(txId) || existingKeys.has(compositeKey)) {
        dupes += 1;
        continue;
      }

      existingIds.add(txId);
      existingKeys.add(compositeKey);
      state.transactions.push({ id: txId, date: dateStr, type, category, paymentMode, isRefund, description, amount: roundedAmt });
      added += 1;
    }

    state.lastImportSummary = `+${added} added · ${dupes} dupes skipped · ${dropped} dropped · ${imputed} imputed`;
    saveTransactions();
    renderAll();
    showToast(`CSV Import: ${added} added, ${dupes} duplicates skipped, ${dropped} dropped.`, {
      isError: added === 0 && dropped > 0
    });
  }

  function escapeCsvField(val) {
    const str = String(val);
    if (str.includes(",") || str.includes('"') || str.includes("\n") || str.includes("\r")) {
      return '"' + str.replace(/"/g, '""') + '"';
    }
    return str;
  }

  function downloadBlob(content, filename, mimeType) {
    const blob = new Blob([content], { type: mimeType });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  function exportCsv(rows, filename) {
    const header = ["transaction_id", "date", "type", "category", "payment_mode", "is_refund", "description", "amount"];
    const sorted = [...rows].sort((a, b) => a.date.localeCompare(b.date) || a.id.localeCompare(b.id));
    const lines = [header.join(",")];
    sorted.forEach((tx) => {
      lines.push([
        escapeCsvField(tx.id),
        escapeCsvField(tx.date),
        escapeCsvField(tx.type),
        escapeCsvField(tx.category),
        escapeCsvField(tx.paymentMode || "UPI"),
        escapeCsvField(tx.isRefund ? 1 : 0),
        escapeCsvField(tx.description),
        escapeCsvField(tx.amount)
      ].join(","));
    });
    downloadBlob(lines.join("\n") + "\n", filename, "text/csv;charset=utf-8;");
  }

  function exportJsonSummary() {
    const monthly = computeMonthlySeries(state.transactions);
    const iqrInfo = computeIqrOutliers(state.transactions);
    const health = computeHealthAndForecast(monthly, state.transactions, Math.max(1, monthly.length));
    const payload = {
      generatedAt: new Date().toISOString(),
      author: "Rashmi Rajput (@rashmi604)",
      monthlyBudget: state.monthlyBudget,
      savingsGoal: state.savingsGoal,
      categoryBudgets: state.categoryBudgets,
      healthScore: health,
      iqrAudit: {
        q1: iqrInfo.q1,
        q3: iqrInfo.q3,
        iqr: iqrInfo.iqr,
        upperCutoff: iqrInfo.upperCutoff,
        outlierCount: iqrInfo.outliers.length
      },
      monthlySeries: monthly,
      transactions: state.transactions
    };
    downloadBlob(JSON.stringify(payload, null, 2), "finpulse_analytics_summary.json", "application/json");
    showToast("Exported analytics JSON summary.");
  }

  function bindEvents() {
    els.navItems.forEach((btn) => {
      btn.addEventListener("click", () => switchView(btn.getAttribute("data-view")));
    });

    els.openSidebarBtn.addEventListener("click", openMobileSidebar);
    els.closeSidebarBtn.addEventListener("click", closeMobileSidebar);
    els.sidebarBackdrop.addEventListener("click", closeMobileSidebar);

    els.themeToggleBtn.addEventListener("click", () => {
      applyTheme(state.theme === "dark" ? "light" : "dark");
      renderCharts();
    });

    els.monthFilter.addEventListener("change", (e) => {
      state.monthFilter = e.target.value;
      state.currentPage = 1;
      renderAll();
    });

    els.openAddModalBtn.addEventListener("click", () => openTransactionModal(null));
    els.closeTxModalBtn.addEventListener("click", closeTransactionModal);
    els.cancelTxModalBtn.addEventListener("click", closeTransactionModal);
    els.txModal.addEventListener("click", (e) => {
      if (e.target === els.txModal) closeTransactionModal();
    });

    els.txType.addEventListener("change", () => populateModalCategories());
    els.transactionForm.addEventListener("submit", handleSaveTransaction);

    els.typeFilter.addEventListener("change", (e) => {
      state.typeFilter = e.target.value;
      state.currentPage = 1;
      renderTable();
    });
    els.categoryFilter.addEventListener("change", (e) => {
      state.categoryFilter = e.target.value;
      state.currentPage = 1;
      renderTable();
    });
    els.searchInput.addEventListener("input", (e) => {
      state.searchQuery = e.target.value;
      state.currentPage = 1;
      renderTable();
    });
    els.pageSizeSelect.addEventListener("change", (e) => {
      state.pageSize = e.target.value;
      state.currentPage = 1;
      renderTable();
    });

    els.prevPageBtn.addEventListener("click", () => {
      if (state.currentPage > 1) {
        state.currentPage -= 1;
        renderTable();
      }
    });
    els.nextPageBtn.addEventListener("click", () => {
      state.currentPage += 1;
      renderTable();
    });

    els.sortButtons.forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.getAttribute("data-sort");
        if (state.sortKey === key) {
          state.sortDir = state.sortDir === "asc" ? "desc" : "asc";
        } else {
          state.sortKey = key;
          state.sortDir = key === "date" || key === "amount" ? "desc" : "asc";
        }
        els.sortButtons.forEach((b) => {
          const isMe = b === btn;
          b.classList.toggle("active", isMe);
          const arrow = b.querySelector(".sort-arrow");
          if (arrow) arrow.textContent = isMe ? (state.sortDir === "asc" ? "▲" : "▼") : "";
        });
        renderTable();
      });
    });

    els.transactionTableBody.addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-action]");
      if (!btn) return;
      const action = btn.getAttribute("data-action");
      const id = btn.getAttribute("data-id");
      if (action === "delete") handleDeleteTransaction(id);
      if (action === "edit") {
        const tx = state.transactions.find((t) => t.id === id);
        if (tx) openTransactionModal(tx);
      }
    });

    els.budgetForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const val = parseFloat(els.budgetInput.value);
      if (!Number.isFinite(val) || val <= 0) {
        els.budgetInput.value = state.monthlyBudget;
        showToast("Monthly budget must be greater than ₹0.", { isError: true });
        return;
      }
      state.monthlyBudget = Math.round(val * 100) / 100;
      saveBudget();
      renderAll();
      showToast("Monthly budget updated to " + formatCurrency(state.monthlyBudget) + ".");
    });

    els.syncBudgetFromCatsBtn.addEventListener("click", () => {
      const sum = Object.values(state.categoryBudgets).reduce((a, b) => a + Number(b || 0), 0);
      state.monthlyBudget = Math.round(sum * 100) / 100;
      saveBudget();
      renderAll();
      showToast("Synced monthly budget to sum of category caps (" + formatCurrency(state.monthlyBudget) + ").");
    });

    els.savingsGoalForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const val = parseFloat(els.savingsGoalInput.value);
      if (!Number.isFinite(val) || val <= 0) {
        els.savingsGoalInput.value = state.savingsGoal;
        showToast("Savings goal must be greater than ₹0.", { isError: true });
        return;
      }
      state.savingsGoal = Math.round(val * 100) / 100;
      saveSavingsGoal();
      renderBudgetsAndGoals();
      showToast("Savings goal updated to " + formatCurrency(state.savingsGoal) + ".");
    });

    els.importCsvBtn.addEventListener("click", () => {
      els.importCsvInput.value = "";
      els.importCsvInput.click();
    });
    els.importCsvInput.addEventListener("change", (e) => {
      const file = e.target.files && e.target.files[0];
      if (!file) return;
      const reader = new FileReader();
      reader.onload = (evt) => handleImportCsvText(String(evt.target.result || ""));
      reader.readAsText(file, "UTF-8");
    });

    els.exportCsvBtn.addEventListener("click", () => {
      exportCsv(state.transactions, "finpulse_cleaned_transactions.csv");
      showToast(`Exported ${state.transactions.length} transactions to CSV.`);
    });
    els.exportFilteredCsvBtn.addEventListener("click", () => {
      const rows = getFilteredSortedTransactions();
      exportCsv(rows, "finpulse_filtered_transactions.csv");
      showToast(`Exported ${rows.length} filtered transactions to CSV.`);
    });
    els.exportJsonBtn.addEventListener("click", exportJsonSummary);
    els.printReportBtn.addEventListener("click", () => window.print());

    els.resetSampleBtn.addEventListener("click", () => {
      state.transactions = defaults.transactions.map((t) => ({ ...t }));
      state.monthlyBudget = defaults.monthlyBudget;
      state.savingsGoal = defaults.savingsGoal || 200000;
      state.categoryBudgets = { ...defaults.categoryBudgets };
      state.monthFilter = "all";
      state.typeFilter = "all";
      state.categoryFilter = "all";
      state.searchQuery = "";
      state.currentPage = 1;
      state.lastImportSummary = "96 canonical records restored";
      els.typeFilter.value = "all";
      els.searchInput.value = "";
      saveTransactions();
      saveBudget();
      saveCategoryBudgets();
      saveSavingsGoal();
      renderAll();
      showToast("Restored 96 canonical sample transactions & default caps.");
    });

    els.clearAllBtn.addEventListener("click", () => {
      if (!state.transactions.length) {
        showToast("Ledger is already empty.");
        return;
      }
      const backup = state.transactions.map((t) => ({ ...t }));
      state.transactions = [];
      state.monthFilter = "all";
      saveTransactions();
      renderAll();
      showToast(`Cleared all ${backup.length} transactions.`, {
        actionLabel: "Undo",
        onAction: () => {
          state.transactions = backup;
          saveTransactions();
          renderAll();
        }
      });
    });

    window.addEventListener("resize", renderCharts);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && !els.txModal.classList.contains("hidden")) {
        closeTransactionModal();
      }
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        switchView("ledger");
        els.searchInput.focus();
      }
    });
  }

  function init() {
    loadState();
    populateModalCategories();
    bindEvents();
    renderAll();
    const initialView = new URLSearchParams(window.location.search).get("view")
      || window.location.hash.replace("#", "");
    if (VIEW_META[initialView]) {
      switchView(initialView);
    }
  }

  document.addEventListener("DOMContentLoaded", init);
})();
