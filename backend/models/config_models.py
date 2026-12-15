from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from db.database import Base

class SiteConfig(Base):
    __tablename__= "Site_Config"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    hotel_name = Column(String(150), nullable=False, default="ADSO hotel")
    nit = Column(String(50), nullable=True, default="00000000-0")
    addres = Column(String(255), nullable=True, default="Barrio x, carrera y calle z")
    phone = Column(String(50), nullable=True, default="300-0000000")
    email = Column(String(120), nullable=True, default="miemail@gmail.com")
    logo_url = Column(String(255), nullable=True, default="/static/images/logo.png")
    google_maps_embed = Column(Text, nullable=True, default="")
    facebook_url = Column(String(255), nullable=True, default="")
    instagram_url = Column(String(255), nullable=True, default="")
    check_in_time = Column(String(10), nullable=False, default="15:00")
    check_out_time = Column(String(10), nullable=False, default="11:00")

    #Columnas JSONB nativas de postgreSQL para listas dinamicas del fronted
    social_networks = Column(JSONB, nullable=False, default=list)
    menu = Column(JSONB, nullable=False, default=list)

    