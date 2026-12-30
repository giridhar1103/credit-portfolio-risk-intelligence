-- Loan term drives two results that look like something else: the drop in default rate after the
-- maturity rule, and the baseline expected loss. These tables measure how much.

CREATE OR REPLACE TABLE mart_term_vintage AS
SELECT
    term_months,
    issue_year,
    count(*) AS issued_loans,
    count(*) FILTER (WHERE is_model_eligible) AS resolved_loans,
    count(*) FILTER (WHERE is_default_strict) AS defaults,
    count(*) FILTER (WHERE is_model_eligible) / count(*) AS resolved_share,
    count(*) FILTER (WHERE is_default_strict)
        / nullif(count(*) FILTER (WHERE is_model_eligible), 0) AS resolved_default_rate,
    count(*) FILTER (WHERE is_default_strict) / count(*) AS defaults_per_issued_loan,
    bool_and(is_contractually_mature) AS is_fully_matured
FROM fact_loan
WHERE issue_date IS NOT NULL AND funded_amount IS NOT NULL AND term_months IS NOT NULL
GROUP BY term_months, issue_year
ORDER BY term_months, issue_year;

-- Splits the change in default rate into a part within each term and a part from the change in
-- term mix. Averaging the two populations' weights makes the parts add up exactly.
CREATE OR REPLACE TABLE mart_maturity_decomposition AS
WITH by_term AS (
    SELECT
        term_months,
        count(*) AS resolved_loans,
        avg(is_default_strict::INTEGER) AS resolved_default_rate,
        count(*) FILTER (WHERE is_contractually_mature) AS matured_loans,
        coalesce(
            avg(is_default_strict::INTEGER) FILTER (WHERE is_contractually_mature),
            avg(is_default_strict::INTEGER)
        ) AS matured_default_rate
    FROM fact_loan
    WHERE is_model_eligible AND issue_date IS NOT NULL AND funded_amount IS NOT NULL
    GROUP BY term_months
), shares AS (
    SELECT
        *,
        resolved_loans / sum(resolved_loans) OVER () AS resolved_share,
        matured_loans / sum(matured_loans) OVER () AS matured_share
    FROM by_term
)
SELECT
    *,
    100 * (matured_default_rate - resolved_default_rate) * (resolved_share + matured_share) / 2
        AS within_term_change_pp,
    100 * (matured_share - resolved_share) * (resolved_default_rate + matured_default_rate) / 2
        AS term_mix_change_pp
FROM shares
ORDER BY term_months;

-- Baseline expected loss again, with PD set by grade and term instead of grade alone. Thin cells
-- are smoothed toward the grade PD. LGD stays at the grade benchmark.
CREATE OR REPLACE TABLE mart_expected_loss_term_check AS
WITH cells AS (
    SELECT
        grade,
        term_months,
        count(*) AS loans,
        sum(is_default_strict::INTEGER) AS defaults
    FROM fact_loan
    WHERE is_model_eligible AND is_contractually_mature AND funded_amount IS NOT NULL
    GROUP BY grade, term_months
), scored AS (
    SELECT
        loan.term_months,
        loan.outstanding_principal,
        benchmark.benchmark_lgd,
        CASE WHEN loan.is_default_strict THEN 1.0 ELSE benchmark.benchmark_pd END AS grade_pd,
        CASE WHEN loan.is_default_strict THEN 1.0 ELSE (
            coalesce(cells.defaults, 0) + {{pd_smoothing_observations}} * benchmark.benchmark_pd
        ) / (coalesce(cells.loans, 0) + {{pd_smoothing_observations}}) END AS grade_term_pd
    FROM fact_loan AS loan
    JOIN dim_grade_risk_benchmark AS benchmark USING (grade)
    LEFT JOIN cells ON cells.grade = loan.grade AND cells.term_months = loan.term_months
    WHERE loan.is_open_book
)
SELECT
    term_months,
    count(*) AS loans,
    sum(outstanding_principal) AS exposure_at_default,
    sum(outstanding_principal * grade_pd * benchmark_lgd) AS expected_loss_grade_pd,
    sum(outstanding_principal * grade_term_pd * benchmark_lgd) AS expected_loss_grade_term_pd
FROM scored
GROUP BY term_months
ORDER BY term_months;
