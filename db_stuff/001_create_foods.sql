CREATE TABLE IF NOT EXISTS foods (
    id            INT PRIMARY KEY,
    name          VARCHAR(255) NOT NULL,
    category      VARCHAR(100) NOT NULL,
    unit          VARCHAR(50)  NOT NULL,
    price         DECIMAL(6,2) NOT NULL,
    image_url     VARCHAR(500) NOT NULL,
    image_licence VARCHAR(50)  NOT NULL
);