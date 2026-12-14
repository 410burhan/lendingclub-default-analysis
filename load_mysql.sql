
CREATE DATABASE IF NOT EXISTS lending;
USE lending;

DROP TABLE IF EXISTS loans;
CREATE TABLE loans (
    id                  VARCHAR(20),
    loan_amnt           DECIMAL(12,2),
    int_rate            DECIMAL(6,2),
    installment         DECIMAL(12,2),
    grade               CHAR(1),
    sub_grade           VARCHAR(3),
    emp_length          VARCHAR(20),
    home_ownership      VARCHAR(20),
    annual_inc          DECIMAL(14,2),
    verification_status VARCHAR(30),
    loan_status         VARCHAR(60),
    purpose             VARCHAR(40),
    addr_state          CHAR(2),
    dti                 DECIMAL(8,2),
    fico_range_low      DECIMAL(6,1),
    fico_range_high     DECIMAL(6,1),
    delinq_2yrs         DECIMAL(6,1),
    inq_last_6mths      DECIMAL(6,1),
    open_acc            DECIMAL(6,1),
    pub_rec             DECIMAL(6,1),
    revol_util          DECIMAL(8,2),
    total_acc           DECIMAL(6,1),
    application_type    VARCHAR(20),
    is_default          TINYINT,
    term_months         DECIMAL(4,0),
    issue_year          INT,
    fico_avg            DECIMAL(6,1),
    dti_band            VARCHAR(10),
    income_band         VARCHAR(10)
);


