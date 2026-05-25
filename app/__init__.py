from flask import Flask, session, current_app
from config import Config
from app.models.cart_model import contar_items_carrito
from app.extensions import mail


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    mail.init_app(app)
    from app.routes.home_routes import home_bp
    from app.routes.auth_routes import auth_bp
    from app.routes.product_routes import product_bp
    from app.routes.cart_routes import cart_bp
    from app.routes.favorite_routes import favorite_bp
    from app.routes.checkout_routes import checkout_bp
    from app.routes.payment_routes import payment_bp
    from app.routes.receipt_routes import receipt_bp
    from app.routes.profile_routes import profile_bp
    from app.routes.seller_routes import seller_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.document_routes import document_bp

    app.register_blueprint(home_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(product_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(favorite_bp)
    app.register_blueprint(checkout_bp)
    app.register_blueprint(payment_bp)
    app.register_blueprint(receipt_bp)
    app.register_blueprint(profile_bp)
    app.register_blueprint(seller_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(document_bp)

    # 🔹 CONTADOR DEL CARRITO
    @app.context_processor
    def inject_cart_count():
        usuario_id = session.get("usuario_id")

        if usuario_id:
            return {"cart_count": contar_items_carrito(usuario_id)}

        return {"cart_count": 0}

    # 🔥 CONFIG PARA MERCADO PAGO
    @app.context_processor
    def inject_config():
        return dict(config=current_app.config)

    return app