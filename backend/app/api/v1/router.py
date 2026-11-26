# APIRouter combines routers
from fastapi import APIRouter

# import the endpoint routers
from app.api.v1.endpoints import auth, businesses, delivery_zones, faqs, products, webhooks

# the main v1 router
api_router = APIRouter()

# add the auth routes
api_router.include_router(auth.router)
# add the business routes
api_router.include_router(businesses.router)
# add the product routes
api_router.include_router(products.router)
# add the FAQ routes
api_router.include_router(faqs.router)
# add the delivery zone routes
api_router.include_router(delivery_zones.router)
# add the WhatsApp webhook routes
api_router.include_router(webhooks.router)