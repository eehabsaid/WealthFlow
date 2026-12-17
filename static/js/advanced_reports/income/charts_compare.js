"use strict";

// ── Income Analytics — compare-mode charts (yoy / mom) ──

function _incomeDrawCompare(D, c1, c2) {
  const S = window._incomeState;
  const active = _incomeActiveSources(D);
  const months = S.months.length ? S.months : Array.from({ length: 12 }, (_, i) => i + 1);
  const P = D.periods;
  const labA = _incomePeriodLabel(P[0]);
  const labB = _incomePeriodLabel(P[1]);
  const tc = _incomeThemeColors();

  if (S.mode === "yoy") {
    const line = (col, lab, period) => ({
      label: lab,
      data: months.map((m) => byMonthSrc(D, period, m)),
      borderColor: col,
      backgroundColor: themeColorAlpha(col, 0.2),
      fill: true,
      tension: 0.35,
      pointRadius: 3,
    });
    window._incomeCharts.push(
      new Chart(c1, {
        type: "line",
        data: {
          labels: months.map((m) => _incomeMonthName(m, "short")),
          datasets: [line(tc.seriesA, labA, "A"), line(tc.seriesB, labB, "B")].concat(
            _incomeExpenseSets(D, months, [
              ["A", labA, tc.seriesA],
              ["B", labB, tc.seriesB],
            ])
          ),
        },
        options: _incomeChartBaseOpts(false, false),
      })
    );
  } else {
    window._incomeCharts.push(
      new Chart(c1, {
        type: "bar",
        data: {
          labels: active.map((s) => _incomeSourceLabel(s.id)),
          datasets: [
            {
              label: labA,
              data: active.map((s) => _incomeGroup(D, s.id).amount_a),
              backgroundColor: tc.seriesA,
              borderRadius: 5,
              maxBarThickness: 40,
            },
            {
              label: labB,
              data: active.map((s) => _incomeGroup(D, s.id).amount_b),
              backgroundColor: tc.seriesB,
              borderRadius: 5,
              maxBarThickness: 40,
            },
          ],
        },
        options: _incomeChartBaseOpts(false, false),
      })
    );
  }

  if (S.mode === "yoy") {
    window._incomeCharts.push(
      new Chart(c2, {
        type: "bar",
        data: {
          labels: active.map((s) => _incomeSourceLabel(s.id)),
          datasets: [
            {
              label: labA,
              data: active.map((s) => _incomeGroup(D, s.id).amount_a),
              backgroundColor: tc.seriesA,
              borderRadius: 4,
            },
            {
              label: labB,
              data: active.map((s) => _incomeGroup(D, s.id).amount_b),
              backgroundColor: tc.seriesB,
              borderRadius: 4,
            },
          ],
        },
        options: _incomeChartBaseOpts(false, true),
      })
    );
  } else {
    const d = active.map((s) => _incomeGroup(D, s.id).amount_b - _incomeGroup(D, s.id).amount_a);
    window._incomeCharts.push(
      new Chart(c2, {
        type: "bar",
        data: {
          labels: active.map((s) => _incomeSourceLabel(s.id)),
          datasets: [
            {
              label: t("income_change", "Change"),
              data: d,
              backgroundColor: d.map((v) => (v >= 0 ? tc.up : tc.down)),
              borderRadius: 4,
            },
          ],
        },
        options: {
          ..._incomeChartBaseOpts(false, true),
          plugins: { ..._incomeChartBaseOpts(false, true).plugins, legend: { display: false } },
        },
      })
    );
  }
}
