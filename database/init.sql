-- 消防查验大模型数据库初始化脚本
-- 创建数据库
CREATE DATABASE IF NOT EXISTS fire_inspection_db 
    DEFAULT CHARACTER SET utf8mb4 
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE fire_inspection_db;

-- 条文主表
CREATE TABLE IF NOT EXISTS fire_code_clause (
    id            BIGINT PRIMARY KEY AUTO_INCREMENT,
    code_id       VARCHAR(50)   NOT NULL COMMENT '规范编号，如 GB50160',
    code_name     VARCHAR(200)  NOT NULL COMMENT '规范名称',
    chapter       VARCHAR(20)   NOT NULL COMMENT '章节号，如 4.2',
    clause_no     VARCHAR(50)   NOT NULL COMMENT '条文编号，如 4.2.3',
    clause_title  VARCHAR(500)  COMMENT '条文标题',
    clause_text   TEXT          NOT NULL COMMENT '条文正文',
    clause_type   ENUM('强制性','推荐性','说明性') COMMENT '条文类型',
    version       VARCHAR(20)   COMMENT '规范版本，如 2018',
    effective_date DATE         COMMENT '生效日期',
    is_active     BOOLEAN       DEFAULT TRUE COMMENT '是否现行有效',
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_code_id (code_id),
    INDEX idx_clause_no (clause_no),
    INDEX idx_code_clause (code_id, clause_no)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='条文主表';

-- 条文关系表
CREATE TABLE IF NOT EXISTS clause_relation (
    id            BIGINT PRIMARY KEY AUTO_INCREMENT,
    source_clause_id BIGINT NOT NULL COMMENT '源条文ID',
    target_clause_id BIGINT NOT NULL COMMENT '目标条文ID',
    relation_type ENUM('依据','细化','冲突','配套','替代') NOT NULL COMMENT '关系类型',
    description   VARCHAR(500) COMMENT '关系说明',
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (source_clause_id) REFERENCES fire_code_clause(id),
    FOREIGN KEY (target_clause_id) REFERENCES fire_code_clause(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='条文关系表';

-- 条文释义表
CREATE TABLE IF NOT EXISTS clause_interpretation (
    id            BIGINT PRIMARY KEY AUTO_INCREMENT,
    clause_id     BIGINT NOT NULL COMMENT '关联条文ID',
    source        VARCHAR(200)  COMMENT '来源（函复/会议纪要/专著）',
    interpret_text TEXT         NOT NULL COMMENT '释义内容',
    publish_date  DATE          COMMENT '发布日期',
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (clause_id) REFERENCES fire_code_clause(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='条文释义表';

-- 查验模板表
CREATE TABLE IF NOT EXISTS inspection_template (
    id            BIGINT PRIMARY KEY AUTO_INCREMENT,
    template_name VARCHAR(200)  NOT NULL COMMENT '模板名称',
    building_type VARCHAR(100)  NOT NULL COMMENT '建筑类型',
    fire_risk_category VARCHAR(50) COMMENT '火灾危险性类别',
    template_content TEXT       NOT NULL COMMENT '模板内容（JSON格式）',
    is_active     BOOLEAN       DEFAULT TRUE,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_building_type (building_type)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='查验模板表';

-- 查验记录表
CREATE TABLE IF NOT EXISTS inspection_record (
    id            BIGINT PRIMARY KEY AUTO_INCREMENT,
    project_name  VARCHAR(200)  NOT NULL COMMENT '项目名称',
    building_type VARCHAR(100)  NOT NULL COMMENT '建筑类型',
    fire_risk_category VARCHAR(50) COMMENT '火灾危险性类别',
    inspection_data TEXT        COMMENT '查验数据（JSON格式）',
    report_content TEXT         COMMENT '生成的报告内容',
    status        VARCHAR(20)   DEFAULT 'draft' COMMENT '状态：draft/final',
    created_by    VARCHAR(100)  COMMENT '创建人',
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_project_name (project_name),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='查验记录表';

-- 用户查询日志表
CREATE TABLE IF NOT EXISTS user_query_log (
    id            BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id       VARCHAR(100)  COMMENT '用户ID',
    query_type    VARCHAR(50)   NOT NULL COMMENT '查询类型：检索/生成/冲突判断',
    query_content TEXT          NOT NULL COMMENT '查询内容',
    response_content TEXT       COMMENT '响应内容',
    response_time_ms BIGINT     COMMENT '响应时间（毫秒）',
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_user_id (user_id),
    INDEX idx_query_type (query_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户查询日志表';

-- 插入示例数据
INSERT INTO fire_code_clause (code_id, code_name, chapter, clause_no, clause_title, clause_text, clause_type, version, is_active) VALUES
('GB50160', '石油化工企业设计防火标准', '4.2', '4.2.3', '装置内布置', '装置内的设备、建筑物平面布置的防火间距，除本规范另有规定外，不应小于表4.2.3的规定。', '强制性', '2018', TRUE),
('GB50160', '石油化工企业设计防火标准', '4.2', '4.2.4', '装置储罐组', '装置储罐组的布置应符合下列规定：1 液化烃储罐总容积小于或等于100m³时，可布置在装置内。', '强制性', '2018', TRUE),
('GB50074', '石油库设计规范', '4.0', '4.0.2', '石油库内建筑物、构筑物之间的防火距离', '石油库内建筑物、构筑物之间的防火距离（罐与罐之间的距离除外），不应小于表4.0.2的规定。', '强制性', '2014', TRUE),
('GB50016', '建筑设计防火规范', '3.3', '3.3.1', '厂房之间及与乙、丙、丁、戊类仓库、民用建筑等的防火间距', '厂房之间及与乙、丙、丁、戊类仓库、民用建筑等的防火间距不应小于表3.3.1的规定。', '强制性', '2014', TRUE);

-- 创建用户并授权
CREATE USER IF NOT EXISTS 'fire_inspection'@'%' IDENTIFIED BY 'fire_inspection_password';
GRANT ALL PRIVILEGES ON fire_inspection_db.* TO 'fire_inspection'@'%';
FLUSH PRIVILEGES;
