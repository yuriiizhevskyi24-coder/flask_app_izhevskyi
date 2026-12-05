import os
class Config:
 SECRET_KEY=os.environ.get("SECRET_KEY","lab6-development-secret-key")
 SQLALCHEMY_TRACK_MODIFICATIONS=False
 SQLALCHEMY_ECHO=True
 SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL","sqlite:///data.sqlite")
 MAX_CONTENT_LENGTH=2*1024*1024
class DevelopmentConfig(Config): DEBUG=True
class TestingConfig(Config): TESTING=True; WTF_CSRF_ENABLED=False; SQLALCHEMY_DATABASE_URI="sqlite://"
class ProductionConfig(Config): DEBUG=False
config_by_name={"development":DevelopmentConfig,"testing":TestingConfig,"production":ProductionConfig}
