-- =====================================================================
--  Employee in a Banking System — PostgreSQL schema
--  Author : Seilkhan Madiyar Kuanyshuly, ISU(US)-24-1-a
--  Usage  : psql -U postgres -c "CREATE DATABASE bankdb;"
--           psql -U postgres -d bankdb -f database/postgres-schema.sql
-- =====================================================================

DROP TABLE IF EXISTS employees;

CREATE TABLE employees (
    id           SERIAL         PRIMARY KEY,
    first_name   VARCHAR(50)    NOT NULL,
    last_name    VARCHAR(50)    NOT NULL,
    email        VARCHAR(100)   NOT NULL UNIQUE,
    position     VARCHAR(50)    NOT NULL,
    department   VARCHAR(50)    NOT NULL,
    branch_code  VARCHAR(10)    NOT NULL,
    salary       NUMERIC(12, 2) NOT NULL CHECK (salary >= 0),
    hire_date    DATE           NOT NULL DEFAULT CURRENT_DATE,
    active       BOOLEAN        NOT NULL DEFAULT TRUE
);

CREATE INDEX idx_employees_department ON employees (department);
CREATE INDEX idx_employees_branch     ON employees (branch_code);

INSERT INTO employees (first_name, last_name, email, position, department, branch_code, salary, hire_date, active) VALUES
 ('Aidos',   'Nurlanov',   'a.nurlanov@nkbank.kz',   'Branch Manager',    'Management',     'PTR-01', 950000.00, '2019-03-11', TRUE),
 ('Aruzhan', 'Sadykova',   'a.sadykova@nkbank.kz',   'Teller',            'Operations',     'PTR-01', 320000.00, '2022-07-01', TRUE),
 ('Timur',   'Bekov',      't.bekov@nkbank.kz',      'Loan Officer',      'Lending',        'PTR-02', 540000.00, '2021-01-18', TRUE),
 ('Dana',    'Omarova',    'd.omarova@nkbank.kz',    'Risk Analyst',      'Risk',           'AST-01', 680000.00, '2020-09-14', TRUE),
 ('Ilya',    'Petrov',     'i.petrov@nkbank.kz',     'IT Specialist',     'IT',             'AST-01', 720000.00, '2023-02-06', TRUE),
 ('Saule',   'Akhmetova',  's.akhmetova@nkbank.kz',  'Customer Advisor',  'Customer Service','PTR-02', 380000.00, '2018-05-21', FALSE);
