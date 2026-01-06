from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime
from typing import List
from .models import SiteResult
import logging

Base = declarative_base()

class SiteModel(Base):
    __tablename__ = 'sites'

    id = Column(Integer, primary_key=True)
    url = Column(String, index=True)
    usability_score = Column(Float, default=0.0)
    style_score = Column(Float, default=0.0)
    code_quality_score = Column(Float, default=0.0)
    color_harmony_score = Column(Float, default=0.0)
    overall_look_score = Column(Float, default=0.0)
    final_score = Column(Float, default=0.0)
    status = Column(String)
    analyzed_at = Column(DateTime, default=datetime.utcnow)

class BadSiteModel(Base):
    __tablename__ = 'bad_sites'

    id = Column(Integer, primary_key=True)
    original_site_id = Column(Integer)  # Reference to the main table logic if needed
    url = Column(String)
    final_score = Column(Float)
    reason = Column(String, nullable=True)
    analyzed_at = Column(DateTime, default=datetime.utcnow)

class DatabaseManager:
    def __init__(self, db_path: str):
        # Allow both sqlite file path or full connection string
        if "://" not in db_path:
            self.engine = create_engine(f'sqlite:///{db_path}')
        else:
            self.engine = create_engine(db_path)
        
        Base.metadata.create_all(self.engine)
        self.Session = sessionmaker(bind=self.engine)
        self.logger = logging.getLogger(__name__)

    def save_results(self, results: List[SiteResult], bad_threshold: float):
        session = self.Session()
        try:
            # Clear existing data for simplicity or append? 
            # Requirement implies we are analyzing a list. Let's append but maybe we should handle duplicates.
            # For this task, we will just insert new records.
            
            for res in results:
                # 1. Save to main sites table
                site_record = SiteModel(
                    url=res.url,
                    usability_score=res.metrics.usability,
                    style_score=res.metrics.style,
                    code_quality_score=res.metrics.code_quality,
                    color_harmony_score=res.metrics.color_harmony,
                    overall_look_score=res.metrics.overall_look,
                    final_score=res.final_score,
                    status=res.status
                )
                session.add(site_record)
                session.flush() # to get ID

                # 2. If bad, save to bad_sites
                if res.final_score <= bad_threshold and res.status != 'unavailable':
                    bad_site = BadSiteModel(
                        original_site_id=site_record.id,
                        url=res.url,
                        final_score=res.final_score,
                        reason=f"Score {res.final_score} is below threshold {bad_threshold}"
                    )
                    session.add(bad_site)
            
            session.commit()
            self.logger.info(f"Successfully saved {len(results)} records to database.")
            
        except Exception as e:
            session.rollback()
            self.logger.error(f"Error saving to database: {e}")
            raise
        finally:
            session.close()
