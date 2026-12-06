-- 实验一：初始化 user_lab 数据库
-- 将 change_this_password 替换为自己设置的实验密码后再执行。
-- 需要具有建库、建用户和授权权限的账户（例如 root）。

CREATE DATABASE IF NOT EXISTS user_lab CHARACTER SET utf8mb4;

CREATE USER IF NOT EXISTS 'labuser'@'localhost' IDENTIFIED BY 'change_this_password';
GRANT ALL PRIVILEGES ON user_lab.* TO 'labuser'@'localhost';

USE user_lab;

CREATE TABLE IF NOT EXISTS users (
    id BIGINT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL
);
