from pydantic import BaseModel
from typing import List, Optional

class SocialNetwork(BaseModel):
    name: str
    url: str
    icon: str

class MenuItem(BaseModel):
    title: str
    path: str

class SiteConfigBase(BaseModel):
    hotel_name: str = "ADSO hotel"
    nit: Optional[str] = ""
    addres: Optional[str] = ""
    phone: Optional[str] = ""
    email: Optional[str] = ""
    logo_url: Optional[str] = "/static/images/logo.png"
    google_maps_embed: Optional[str] = ""
    facebook_url: Optional[str] = ""
    instagram_url:  Optional[str] = ""
    check_in_time: Optional[str] = "15:00"
    check_out_time: Optional[str] = "11:00"
    social_networks: List[SocialNetwork] = []
    menu: List[MenuItem] = []

class SiteConfigUpdate(SiteConfigBase):
    pass

class SiteConfigResponse(SiteConfigBase):
    id: int

    class config:
        from_atributes = True