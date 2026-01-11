"""
The database loan.db consists of 5 tables:
   1. customers - table containing customer data
   2. loans - table containing loan data pertaining to customers
   3. credit - table containing credit and creditscore data pertaining to customers
   4. repayments - table containing loan repayment data pertaining to customers
   5. months - table containing month name and month ID data

You are required to make use of your knowledge in SQL to query the database object (saved as loan.db) and return the requested information.
Simply fill in the vacant space wrapped in triple quotes per question (each function represents a question)

NOTE:
The database will be reset when grading each section. Any changes made to the database in the previous `SQL` section can be ignored.
Each question in this section is isolated unless it is stated that questions are linked.
Remember to clean your data

"""


def question_1():
    """
    Make use of a JOIN to find the `AverageIncome` per `CustomerClass`
    """

    qry = """
    SELECT
    b.CustomerClass,
    AVG(a.Income) AS AverageIncome
    FROM (
    SELECT DISTINCT CustomerID, Income
    FROM customers
    ) a
    LEFT JOIN credit b
    ON a.CustomerID = b.CustomerID
    GROUP BY b.CustomerClass
    ORDER BY b.CustomerClass;
"""

    return qry


def question_2():
    """
    Make use of a JOIN to return a breakdown of the number of 'RejectedApplications' per 'Province'.
    Ensure consistent use of either the abbreviated or full version of each province, matching the format found in the customer table.
    """
    """
    Not the most efficient way to code this however, I preferred to use a simple approach here as I'm not very experienced with duckdb functions
    """

    qry = """
    SELECT
    CASE
        WHEN c.Region = 'GT' THEN 'Gauteng'
        WHEN c.Region = 'WC' THEN 'WesternCape'
        WHEN c.Region = 'KZN' THEN 'KwaZulu-Natal'
        WHEN c.Region = 'NC' THEN 'NorthernCape'
        WHEN c.Region = 'EC' THEN 'EasternCape'
        WHEN c.Region = 'NW' THEN 'NorthWest'
        WHEN c.Region = 'FS' THEN 'FreeState'
        WHEN c.Region = 'LP' THEN 'Limpopo'
        WHEN c.Region = 'MP' THEN 'Mpumalanga'
        ELSE c.Region
    END AS Province,
    COUNT(*) AS RejectedApplications
    FROM loans a
    JOIN customers c
    ON a.CustomerID = c.CustomerID
    WHERE a.ApprovalStatus = 'Rejected'
    GROUP BY
    CASE
        WHEN c.Region = 'GT' THEN 'Gauteng'
        WHEN c.Region = 'WC' THEN 'WesternCape'
        WHEN c.Region = 'KZN' THEN 'KwaZulu-Natal'
        WHEN c.Region = 'NC' THEN 'NorthernCape'
        WHEN c.Region = 'EC' THEN 'EasternCape'
        WHEN c.Region = 'NW' THEN 'NorthWest'
        WHEN c.Region = 'FS' THEN 'FreeState'
        WHEN c.Region = 'LP' THEN 'Limpopo'
        WHEN c.Region = 'MP' THEN 'Mpumalanga'
        ELSE c.Region
    END
    ORDER BY Province;
    """

    return qry


def question_3():
    """
    Making use of the `INSERT` function, create a new table called `financing` which will include the following columns:
    `CustomerID`,`Income`,`LoanAmount`,`LoanTerm`,`InterestRate`,`ApprovalStatus` and `CreditScore`

    Do not return the new table, just create it.
    """

    qry = """
    
    CREATE TABLE financing (
    CustomerID      INT,
    Income          INT,
    LoanAmount      INT,
    LoanTerm        INT,
    InterestRate    DECIMAL(4,2),
    ApprovalStatus  VARCHAR(20),
    CreditScore     INT
    );

    INSERT INTO financing (
    CustomerID,
    Income,
    LoanAmount,
    LoanTerm,
    InterestRate,
    ApprovalStatus,
    CreditScore
    )
    SELECT
    c.CustomerID,
    c.Income,
    a.LoanAmount,
    a.LoanTerm,
    a.InterestRate,
    a.ApprovalStatus,
    cr.CreditScore
    FROM customers c
    JOIN loans a
    ON c.CustomerID = a.CustomerID
    JOIN credit cr
    
    """

    return qry


# Question 4 and 5 are linked


def question_4():
    """
    Using a `CROSS JOIN` and the `months` table, create a new table called `timeline` that sumarises Repayments per customer per month.
    Columns should be: `CustomerID`, `MonthName`, `NumberOfRepayments`, `AmountTotal`.
    Repayments should only occur between 6am and 6pm London Time.
    Null values to be filled with 0.

    Hint: there should be 12x CustomerID = 1.
    """
    """
    I struggled with this query for a while, in the end I found manually mapping the timezones to a new London time field worked best for me.
    """
    

    qry = """
    CREATE TABLE timeline AS
    SELECT
    c.CustomerID,
    m.MonthName,
    COALESCE(COUNT(r.LondonTime), 0) AS NumberOfRepayments,
    COALESCE(SUM(r.Amount), 0) AS AmountTotal
    FROM customers c
    CROSS JOIN months m
    LEFT JOIN (
    SELECT
        CustomerID,
        Amount,
        -- Manually mapped LondonTime using INTERVAL in seconds
        CASE TimeZone
            WHEN 'PST' THEN RepaymentDate + INTERVAL '28800 seconds'   -- PST  +8h *60*60
            WHEN 'IST' THEN RepaymentDate - INTERVAL '19800 seconds'   -- IST  -5.5h *60*60
            WHEN 'JST' THEN RepaymentDate - INTERVAL '32400 seconds'   -- JST  -9h *60*60
            WHEN 'EET' THEN RepaymentDate - INTERVAL '7200 seconds'    -- EET  -2h *60*60
            WHEN 'PNT' THEN RepaymentDate + INTERVAL '25200 seconds'   -- PNT  +7h *60*60
            WHEN 'CST' THEN RepaymentDate + INTERVAL '21600 seconds'   -- CST  +6h *60*60
            WHEN 'GMT' THEN RepaymentDate                                -- GMT  0 *60*60
            WHEN 'CET' THEN RepaymentDate - INTERVAL '3600 seconds'    -- CET  -1h *60*60
            WHEN 'UTC' THEN RepaymentDate                                -- UTC  0 *60*60
        END AS LondonTime
    FROM repayments
    ) r
    ON r.CustomerID = c.CustomerID
   AND EXTRACT(MONTH FROM r.LondonTime) = m.MonthID
   AND EXTRACT(HOUR FROM r.LondonTime) BETWEEN 6 AND 18
    GROUP BY c.CustomerID, m.MonthName
    ORDER BY c.CustomerID, m.MonthName;
    
    """

    return qry


def question_5():
    """
    Make use of conditional aggregation to pivot the `timeline` table such that the columns are as follows:
    `CustomerID`, `JanuaryRepayments`, `JanuaryTotal`,...,`DecemberRepayments`, `DecemberTotal`,...etc
    MonthRepayments columns (e.g JanuaryRepayments) should be integers

    Hint: there should be 1x CustomerID = 1
    """
    """
    Again, there are more effecient ways to write this query, but manually mappiing each month eliminates unknown function compatibility with duckdb
    """

    
    qry = """
    
    SELECT
    CustomerID,
    
    -- January
    CAST(SUM(CASE WHEN MonthName = 'January' THEN NumberOfRepayments ELSE 0 END) AS INT) AS JanuaryRepayments,
    SUM(CASE WHEN MonthName = 'January' THEN AmountTotal ELSE 0 END) AS JanuaryTotal,
    
    -- February
    CAST(SUM(CASE WHEN MonthName = 'February' THEN NumberOfRepayments ELSE 0 END) AS INT) AS FebruaryRepayments,
    SUM(CASE WHEN MonthName = 'February' THEN AmountTotal ELSE 0 END) AS FebruaryTotal,
    
    -- March
    CAST(SUM(CASE WHEN MonthName = 'March' THEN NumberOfRepayments ELSE 0 END) AS INT) AS MarchRepayments,
    SUM(CASE WHEN MonthName = 'March' THEN AmountTotal ELSE 0 END) AS MarchTotal,
    
    -- April
    CAST(SUM(CASE WHEN MonthName = 'April' THEN NumberOfRepayments ELSE 0 END) AS INT) AS AprilRepayments,
    SUM(CASE WHEN MonthName = 'April' THEN AmountTotal ELSE 0 END) AS AprilTotal,
    
    -- May
    CAST(SUM(CASE WHEN MonthName = 'May' THEN NumberOfRepayments ELSE 0 END) AS INT) AS MayRepayments,
    SUM(CASE WHEN MonthName = 'May' THEN AmountTotal ELSE 0 END) AS MayTotal,
    
    -- June
    CAST(SUM(CASE WHEN MonthName = 'June' THEN NumberOfRepayments ELSE 0 END) AS INT) AS JuneRepayments,
    SUM(CASE WHEN MonthName = 'June' THEN AmountTotal ELSE 0 END) AS JuneTotal,
    
    -- July
    CAST(SUM(CASE WHEN MonthName = 'July' THEN NumberOfRepayments ELSE 0 END) AS INT) AS JulyRepayments,
    SUM(CASE WHEN MonthName = 'July' THEN AmountTotal ELSE 0 END) AS JulyTotal,
    
    -- August
    CAST(SUM(CASE WHEN MonthName = 'August' THEN NumberOfRepayments ELSE 0 END) AS INT) AS AugustRepayments,
    SUM(CASE WHEN MonthName = 'August' THEN AmountTotal ELSE 0 END) AS AugustTotal,
    
    -- September
    CAST(SUM(CASE WHEN MonthName = 'September' THEN NumberOfRepayments ELSE 0 END) AS INT) AS SeptemberRepayments,
    SUM(CASE WHEN MonthName = 'September' THEN AmountTotal ELSE 0 END) AS SeptemberTotal,
    
    -- October
    CAST(SUM(CASE WHEN MonthName = 'October' THEN NumberOfRepayments ELSE 0 END) AS INT) AS OctoberRepayments,
    SUM(CASE WHEN MonthName = 'October' THEN AmountTotal ELSE 0 END) AS OctoberTotal,
    
    -- November
    CAST(SUM(CASE WHEN MonthName = 'November' THEN NumberOfRepayments ELSE 0 END) AS INT) AS NovemberRepayments,
    SUM(CASE WHEN MonthName = 'November' THEN AmountTotal ELSE 0 END) AS NovemberTotal,
    
    -- December
    CAST(SUM(CASE WHEN MonthName = 'December' THEN NumberOfRepayments ELSE 0 END) AS INT) AS DecemberRepayments,
    SUM(CASE WHEN MonthName = 'December' THEN AmountTotal ELSE 0 END) AS DecemberTotal

    FROM timeline
    GROUP BY CustomerID
    ORDER BY CustomerID;
    
    """

    return qry


# QUESTION 6 and 7 are linked, Do not be concerned with timezones or repayment times for these question.


def question_6():
    """
    The `customers` table was created by merging two separate tables: one containing data for male customers and the other for female customers.
    Due to an error, the data in the age columns were misaligned in both original tables, resulting in a shift of two places upwards in
    relation to the corresponding CustomerID.

    Create a table called `corrected_customers` with columns: `CustomerID`, `Age`, `CorrectedAge`, `Gender`
    Utilize a window function to correct this mistake in the new `CorrectedAge` column.
    Null values can be input manually - i.e. values that overflow should loop to the top of each gender.

    Also return a result set for this table (ie SELECT * FROM corrected_customers)
    """

    qry = """
    CREATE TABLE corrected_customers AS
    WITH numbered AS (
    SELECT
        CustomerID,
        Age,
        Gender,
        ROW_NUMBER() OVER () AS rn
    FROM customers
    ),
    gender_counts AS (
    SELECT Gender, COUNT(*) AS cnt
    FROM numbered
    GROUP BY Gender
    ),
    shifted AS (
    SELECT
        n.CustomerID,
        n.Age,
        n.Gender,
        n.rn,
        ((n.rn + 2 - 1) % g.cnt) + 1 AS new_rn
    FROM numbered n
    JOIN gender_counts g
    USING (Gender)
    )
    SELECT
    s1.CustomerID,
    s1.Age,
    s2.Age AS CorrectedAge,
    s1.Gender
    FROM shifted s1
    JOIN shifted s2
    ON s1.Gender = s2.Gender
   AND s1.rn = s2.new_rn
    ORDER BY s1.Gender, s1.CustomerID;
    
    
    """

    return qry


def question_7():
    """
    Create a column in corrected_customers called 'AgeCategory' that categorizes customers by age.
    Age categories should be as follows:
        - `Teen`: CorrectedAge < 20
        - `Young Adult`: 20 <= CorrectedAge < 30
        - `Adult`: 30 <= CorrectedAge < 60
        - `Pensioner`: CorrectedAge >= 60

    Make use of a windows function to assign a rank to each customer based on the total number of repayments per age group. Add this into a "Rank" column.
    The ranking should not skip numbers in the sequence, even when there are ties, i.e. 1,2,2,2,3,4 not 1,2,2,2,5,6
    Customers with no repayments should be included as 0 in the result.

    Return columns: `CustomerID`, `Age`, `CorrectedAge`, `Gender`, `AgeCategory`, `Rank`
    """

    qry = """
    SELECT
    cc.CustomerID,
    cc.Age,
    cc.CorrectedAge,
    cc.Gender,
    
    -- Age category
    CASE
        WHEN cc.CorrectedAge < 20 THEN 'Teen'
        WHEN cc.CorrectedAge >= 20 AND cc.CorrectedAge < 30 THEN 'Young Adult'
        WHEN cc.CorrectedAge >= 30 AND cc.CorrectedAge < 60 THEN 'Adult'
        ELSE 'Pensioner'
    END AS AgeCategory,
    
    -- Rank by total repayments within age category
    DENSE_RANK() OVER (
        PARTITION BY
            CASE
                WHEN cc.CorrectedAge < 20 THEN 'Teen'
                WHEN cc.CorrectedAge >= 20 AND cc.CorrectedAge < 30 THEN 'Young Adult'
                WHEN cc.CorrectedAge >= 30 AND cc.CorrectedAge < 60 THEN 'Adult'
                ELSE 'Pensioner'
            END
        ORDER BY COALESCE(t.TotalRepayments, 0) DESC
    ) AS Rank

    FROM corrected_customers cc
    LEFT JOIN (
    -- Sum total repayments per customer
    SELECT CustomerID, SUM(NumberOfRepayments) AS TotalRepayments
    FROM timeline
    GROUP BY CustomerID
    ) t
    ON cc.CustomerID = t.CustomerID

    ORDER BY cc.Gender, cc.CustomerID;
    
    """

    return qry
