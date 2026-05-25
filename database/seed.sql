USE ROSYSEL;

-- =========================================================
-- DATOS MAESTROS
-- =========================================================

INSERT INTO TS_ESTADO_USUARIO(esuEstado)
VALUES
('Activo'),
('Inactivo');

INSERT INTO TS_ROLES(rolNombre)
VALUES
('Administrador'),
('Vendedor'),
('Cliente');

INSERT INTO TS_GENERO(genNombre)
VALUES
('Masculino'),
('Femenino'),
('Otro');

INSERT INTO TS_ESTADO_PRODUCTO(espEstado)
VALUES
('Activo'),
('Inactivo'),
('Oculto');

INSERT INTO TS_CATEGORIA(catNombre)
VALUES
('Accesorios'),
('Comida'),
('Figuras'),
('Joyeria'),
('Musica'),
('Ropa'),
('Dulces'),
('Bebidas');

INSERT INTO TS_ESTADO_CARRITO(escEstado)
VALUES
('Activo'),
('Comprado'),
('Inactivo');

INSERT INTO TS_TIPO_ENTREGA(tenNombre)
VALUES
('Delivery a distintas zonas'),
('Delivery local'),
('Recojo en tienda');

INSERT INTO TS_EMPRESA_DELIVERY(emdNombre, emdDescripcion, emdEstado)
VALUES
('Shalom', 'Empresa de envio para pedidos a distintas zonas', 1);

INSERT INTO TS_ESTADO_VENTA(esvEstado)
VALUES
('Pendiente'),
('Pagada'),
('Anulada');

INSERT INTO TS_ESTADO_ENVIO(eseEstado)
VALUES
('No enviado'),
('Enviado');

INSERT INTO TS_METODO_PAGO(mpNombre)
VALUES
('Yape'),
('Plin'),
('Transferencia bancaria');

INSERT INTO TS_ESTADO_PAGO(espagEstado)
VALUES
('Pendiente'),
('Confirmado'),
('Rechazado');

INSERT INTO TS_TIPO_COMPROBANTE(tcoNombre)
VALUES
('Boleta'),
('Factura');

-- =========================================================
-- UBIGEO BÁSICO DE PRUEBA
-- =========================================================

INSERT INTO TT_DEPARTAMENTO(depNombre)
VALUES
('Junin');

INSERT INTO TT_PROVINCIA(departamentoID, proNombre)
VALUES
(1, 'Huancayo'),
(1, 'Chanchamayo');

INSERT INTO TT_DISTRITO(provinciaID, disNombre)
VALUES
(1, 'Huancayo'),
(1, 'El Tambo'),
(2, 'La Merced');

-- =========================================================
-- PRODUCTOS DE PRUEBA
-- =========================================================

INSERT INTO TP_PRODUCTO (proNombre, proDescripcion, categoriaID, proPrecioVenta, estadoProductoID)
VALUES
('Pocky Chocolate', 'Galletas japonesas sabor chocolate', 7, 8.50, 1),
('Ramune Original', 'Bebida japonesa clásica con gas', 8, 12.00, 1),
('KitKat Matcha', 'Chocolate japonés sabor matcha', 7, 10.00, 1),
('Figura Naruto', 'Figura coleccionable del anime Naruto', 3, 45.00, 1),
('Mochila Anime', 'Mochila temática de estilo anime japonés', 6, 60.00, 1);

INSERT INTO TS_LOTE (productoID, lotCantidadInicial, lotCantidadDisponible, lotPrecioCompra, lotFechaVencimiento)
VALUES
(1, 20, 20, 4.00, '2026-12-31'),
(2, 15, 15, 6.00, '2026-12-31'),
(3, 10, 10, 5.00, '2026-12-31'),
(4, 5, 5, 25.00, NULL),
(5, 8, 8, 30.00, NULL);

INSERT INTO TS_IMAGEN_PRODUCTO (productoID, imgRuta, imgEsPrincipal)
VALUES
(1, 'https://via.placeholder.com/600x450?text=Pocky+Chocolate', 1),
(2, 'https://via.placeholder.com/600x450?text=Ramune+Original', 1),
(3, 'https://via.placeholder.com/600x450?text=KitKat+Matcha', 1),
(4, 'https://via.placeholder.com/600x450?text=Figura+Naruto', 1),
(5, 'https://via.placeholder.com/600x450?text=Mochila+Anime', 1);


INSERT INTO TS_ESTADO_PROMOCION (esprEstado)
VALUES
('Activa'),
('Inactiva'),
('Vencida');
