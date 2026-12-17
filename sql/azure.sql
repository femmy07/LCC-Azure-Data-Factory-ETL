SET XACT_ABORT ON;
BEGIN TRANSACTION;
IF OBJECT_ID(N'dbo.departments',N'U') IS NULL
CREATE TABLE dbo.departments (
    id BIGINT NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date DATE NOT NULL,
    category NVARCHAR(80) NOT NULL
);
IF OBJECT_ID(N'dbo.members',N'U') IS NULL
CREATE TABLE dbo.members (
    id BIGINT NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date DATE NOT NULL,
    category NVARCHAR(80) NOT NULL,
    department_id BIGINT NOT NULL REFERENCES dbo.departments(id)
);
IF OBJECT_ID(N'dbo.attendance',N'U') IS NULL
CREATE TABLE dbo.attendance (
    id BIGINT NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date DATE NOT NULL,
    category NVARCHAR(80) NOT NULL,
    department_id BIGINT NOT NULL REFERENCES dbo.departments(id),
    member_id BIGINT NOT NULL REFERENCES dbo.members(id)
);
IF OBJECT_ID(N'dbo.finance',N'U') IS NULL
CREATE TABLE dbo.finance (
    id BIGINT NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date DATE NOT NULL,
    category NVARCHAR(80) NOT NULL,
    department_id BIGINT NOT NULL REFERENCES dbo.departments(id),
    amount_pence BIGINT NOT NULL CHECK (amount_pence >= 0)
);
IF OBJECT_ID(N'dbo.visitors',N'U') IS NULL
CREATE TABLE dbo.visitors (
    id BIGINT NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date DATE NOT NULL,
    category NVARCHAR(80) NOT NULL,
    department_id BIGINT NOT NULL REFERENCES dbo.departments(id)
);
IF OBJECT_ID(N'dbo.workers',N'U') IS NULL
CREATE TABLE dbo.workers (
    id BIGINT NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date DATE NOT NULL,
    category NVARCHAR(80) NOT NULL,
    department_id BIGINT NOT NULL REFERENCES dbo.departments(id),
    member_id BIGINT NOT NULL REFERENCES dbo.members(id)
);
IF OBJECT_ID(N'dbo.digital',N'U') IS NULL
CREATE TABLE dbo.digital (
    id BIGINT NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date DATE NOT NULL,
    category NVARCHAR(80) NOT NULL,
    department_id BIGINT NOT NULL REFERENCES dbo.departments(id),
    views BIGINT NOT NULL CHECK (views >= 0)
);
IF OBJECT_ID(N'dbo.registrations',N'U') IS NULL
CREATE TABLE dbo.registrations (
    id BIGINT NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date DATE NOT NULL,
    category NVARCHAR(80) NOT NULL,
    department_id BIGINT NOT NULL REFERENCES dbo.departments(id),
    member_id BIGINT NOT NULL REFERENCES dbo.members(id)
);
IF OBJECT_ID(N'dbo.assets',N'U') IS NULL
CREATE TABLE dbo.assets (
    id BIGINT NOT NULL PRIMARY KEY CHECK (id > 0),
    event_date DATE NOT NULL,
    category NVARCHAR(80) NOT NULL,
    department_id BIGINT NOT NULL REFERENCES dbo.departments(id),
    cost_pence BIGINT NOT NULL CHECK (cost_pence >= 0)
);
COMMIT TRANSACTION;
GO
