"""
数据库模型定义
"""
from sqlalchemy import (
    Column, BigInteger, String, Text, DateTime, 
    Boolean, ForeignKey, Enum, Date, Index, create_engine
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime
import enum

Base = declarative_base()


class ClauseType(enum.Enum):
    """条文类型枚举"""
    MANDATORY = "强制性"
    RECOMMENDED = "推荐性"
    EXPLANATORY = "说明性"


class RelationType(enum.Enum):
    """条文关系类型枚举"""
    BASIS = "依据"
    REFINEMENT = "细化"
    CONFLICT = "冲突"
    SUPPORTING = "配套"
    REPLACEMENT = "替代"


class FireCodeClause(Base):
    """条文主表"""
    __tablename__ = "fire_code_clause"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    code_id = Column(String(50), nullable=False, index=True, comment="规范编号，如 GB50160")
    code_name = Column(String(200), nullable=False, comment="规范名称")
    chapter = Column(String(20), nullable=False, comment="章节号，如 4.2")
    clause_no = Column(String(50), nullable=False, index=True, comment="条文编号，如 4.2.3")
    clause_title = Column(String(500), comment="条文标题")
    clause_text = Column(Text, nullable=False, comment="条文正文")
    clause_type = Column(Enum(ClauseType), comment="条文类型")
    version = Column(String(20), comment="规范版本，如 2018")
    effective_date = Column(Date, comment="生效日期")
    is_active = Column(Boolean, default=True, comment="是否现行有效")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 关系
    interpretations = relationship("ClauseInterpretation", back_populates="clause")
    source_relations = relationship("ClauseRelation", foreign_keys="ClauseRelation.source_clause_id", back_populates="source_clause")
    target_relations = relationship("ClauseRelation", foreign_keys="ClauseRelation.target_clause_id", back_populates="target_clause")
    
    __table_args__ = (
        Index('idx_code_clause', 'code_id', 'clause_no'),
    )


class ClauseRelation(Base):
    """条文关系表"""
    __tablename__ = "clause_relation"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    source_clause_id = Column(BigInteger, ForeignKey("fire_code_clause.id"), nullable=False)
    target_clause_id = Column(BigInteger, ForeignKey("fire_code_clause.id"), nullable=False)
    relation_type = Column(Enum(RelationType), nullable=False, comment="关系类型")
    description = Column(String(500), comment="关系说明")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    source_clause = relationship("FireCodeClause", foreign_keys=[source_clause_id], back_populates="source_relations")
    target_clause = relationship("FireCodeClause", foreign_keys=[target_clause_id], back_populates="target_relations")


class ClauseInterpretation(Base):
    """条文释义表"""
    __tablename__ = "clause_interpretation"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    clause_id = Column(BigInteger, ForeignKey("fire_code_clause.id"), nullable=False)
    source = Column(String(200), comment="来源（函复/会议纪要/专著）")
    interpret_text = Column(Text, nullable=False, comment="释义内容")
    publish_date = Column(Date, comment="发布日期")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    clause = relationship("FireCodeClause", back_populates="interpretations")


class InspectionTemplate(Base):
    """查验模板表"""
    __tablename__ = "inspection_template"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    template_name = Column(String(200), nullable=False, comment="模板名称")
    building_type = Column(String(100), nullable=False, comment="建筑类型")
    fire_risk_category = Column(String(50), comment="火灾危险性类别")
    template_content = Column(Text, nullable=False, comment="模板内容（JSON格式）")
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class InspectionRecord(Base):
    """查验记录表"""
    __tablename__ = "inspection_record"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    project_name = Column(String(200), nullable=False, comment="项目名称")
    building_type = Column(String(100), nullable=False, comment="建筑类型")
    fire_risk_category = Column(String(50), comment="火灾危险性类别")
    inspection_data = Column(Text, comment="查验数据（JSON格式）")
    report_content = Column(Text, comment="生成的报告内容")
    status = Column(String(20), default="draft", comment="状态：draft/final")
    created_by = Column(String(100), comment="创建人")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class UserQueryLog(Base):
    """用户查询日志表"""
    __tablename__ = "user_query_log"
    
    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(String(100), comment="用户ID")
    query_type = Column(String(50), nullable=False, comment="查询类型：检索/生成/冲突判断")
    query_content = Column(Text, nullable=False, comment="查询内容")
    response_content = Column(Text, comment="响应内容")
    response_time_ms = Column(BigInteger, comment="响应时间（毫秒）")
    created_at = Column(DateTime, default=datetime.utcnow)


# 数据库引擎和会话
engine = None
SessionLocal = None


def init_engine(database_url: str):
    """初始化数据库引擎"""
    global engine, SessionLocal
    engine = create_engine(database_url, pool_pre_ping=True)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables():
    """创建所有表"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
