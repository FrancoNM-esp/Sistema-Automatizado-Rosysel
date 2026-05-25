CREATE DATABASE IF NOT EXISTS ROSYSEL;
USE ROSYSEL;

-- =========================================================
-- 1. TABLAS MAESTRAS DE USUARIO
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_ESTADO_USUARIO(
  esuID INT PRIMARY KEY AUTO_INCREMENT,
  esuEstado VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS TS_ROLES(
  rolID INT PRIMARY KEY AUTO_INCREMENT,
  rolNombre VARCHAR(30) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS TS_GENERO(
  genID INT PRIMARY KEY AUTO_INCREMENT,
  genNombre VARCHAR(20) NOT NULL UNIQUE
);

-- =========================================================
-- 2. USUARIO
-- =========================================================

CREATE TABLE IF NOT EXISTS TP_USUARIO(
  usuID INT PRIMARY KEY AUTO_INCREMENT,
  usuUserName VARCHAR(25) UNIQUE,
  usuApellidoPaterno VARCHAR(20),
  usuApellidoMaterno VARCHAR(20),
  usuNombres VARCHAR(50) NOT NULL,
  usuFechaNacimiento DATE NOT NULL,
  generoID INT,
  usuDNI VARCHAR(12) NOT NULL UNIQUE,
  usuCorreo VARCHAR(50) UNIQUE,
  usuContrasena VARCHAR(255) NOT NULL,
  rolesID INT NOT NULL DEFAULT 3,
  estadoUsuarioID INT NOT NULL DEFAULT 1,
  usuFechaRegistro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (generoID) REFERENCES TS_GENERO(genID),
  FOREIGN KEY (estadoUsuarioID) REFERENCES TS_ESTADO_USUARIO(esuID),
  FOREIGN KEY (rolesID) REFERENCES TS_ROLES(rolID)
);

-- =========================================================
-- 3. TELEFONOS DEL USUARIO
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_TELEFONO(
  telID INT PRIMARY KEY AUTO_INCREMENT,
  telTipoTelefono VARCHAR(50) NOT NULL,
  telTelefono VARCHAR(12) NOT NULL,
  usuarioID INT NOT NULL,
  telPrincipal BOOLEAN NOT NULL DEFAULT 0,
  FOREIGN KEY (usuarioID) REFERENCES TP_USUARIO(usuID)
);

-- =========================================================
-- 4. UBIGEO
-- =========================================================

CREATE TABLE IF NOT EXISTS TT_DEPARTAMENTO(
  depID INT PRIMARY KEY AUTO_INCREMENT,
  depNombre VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS TT_PROVINCIA(
  proID INT PRIMARY KEY AUTO_INCREMENT,
  departamentoID INT NOT NULL,
  proNombre VARCHAR(50) NOT NULL,
  FOREIGN KEY (departamentoID) REFERENCES TT_DEPARTAMENTO(depID),
  UNIQUE (departamentoID, proNombre)
);

CREATE TABLE IF NOT EXISTS TT_DISTRITO(
  disID INT PRIMARY KEY AUTO_INCREMENT,
  provinciaID INT NOT NULL,
  disNombre VARCHAR(50) NOT NULL,
  FOREIGN KEY (provinciaID) REFERENCES TT_PROVINCIA(proID),
  UNIQUE (provinciaID, disNombre)
);

-- =========================================================
-- 5. DIRECCIONES DEL USUARIO
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_DIRECCION(
  dirID INT PRIMARY KEY AUTO_INCREMENT,
  usuarioID INT NOT NULL,
  distritoID INT NOT NULL,
  dirTipoDireccion VARCHAR(50) NOT NULL,
  dirDireccion VARCHAR(100) NOT NULL,
  dirReferencia VARCHAR(100),
  dirPrincipal BOOLEAN NOT NULL DEFAULT 0,
  FOREIGN KEY (usuarioID) REFERENCES TP_USUARIO(usuID),
  FOREIGN KEY (distritoID) REFERENCES TT_DISTRITO(disID)
);

-- =========================================================
-- 6. PRODUCTO
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_ESTADO_PRODUCTO(
  espID INT PRIMARY KEY AUTO_INCREMENT,
  espEstado VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS TS_CATEGORIA(
  catID INT PRIMARY KEY AUTO_INCREMENT,
  catNombre VARCHAR(30) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS TP_PRODUCTO(
  proID INT PRIMARY KEY AUTO_INCREMENT,
  proNombre VARCHAR(100) NOT NULL,
  proDescripcion VARCHAR(255),
  categoriaID INT NOT NULL,
  proPrecioVenta DECIMAL(10,2) NOT NULL,
  estadoProductoID INT NOT NULL DEFAULT 1,
  proFechaRegistro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (categoriaID) REFERENCES TS_CATEGORIA(catID),
  FOREIGN KEY (estadoProductoID) REFERENCES TS_ESTADO_PRODUCTO(espID),
  CHECK (proPrecioVenta > 0)
);

-- =========================================================
-- 7. LOTES DEL PRODUCTO
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_LOTE(
  lotID INT PRIMARY KEY AUTO_INCREMENT,
  productoID INT NOT NULL,
  lotCantidadInicial INT NOT NULL,
  lotCantidadDisponible INT NOT NULL,
  lotPrecioCompra DECIMAL(10,2) NOT NULL,
  lotFechaIngreso DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  lotFechaVencimiento DATE,
  FOREIGN KEY (productoID) REFERENCES TP_PRODUCTO(proID),
  CHECK (lotCantidadInicial > 0),
  CHECK (lotCantidadDisponible >= 0),
  CHECK (lotCantidadDisponible <= lotCantidadInicial),
  CHECK (lotPrecioCompra > 0)
);

-- =========================================================
-- 8. IMAGENES DEL PRODUCTO
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_IMAGEN_PRODUCTO(
  imgID INT PRIMARY KEY AUTO_INCREMENT,
  productoID INT NOT NULL,
  imgRuta VARCHAR(255) NOT NULL,
  imgEsPrincipal BOOLEAN NOT NULL DEFAULT 0,
  imgFechaRegistro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (productoID) REFERENCES TP_PRODUCTO(proID)
);

-- =========================================================
-- 9. FAVORITOS
-- =========================================================

CREATE TABLE IF NOT EXISTS TP_FAVORITO(
  favID INT PRIMARY KEY AUTO_INCREMENT,
  usuarioID INT NOT NULL,
  productoID INT NOT NULL,
  favFechaRegistro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuarioID) REFERENCES TP_USUARIO(usuID),
  FOREIGN KEY (productoID) REFERENCES TP_PRODUCTO(proID),
  UNIQUE (usuarioID, productoID)
);

-- =========================================================
-- 10. CARRITO
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_ESTADO_CARRITO(
  escID INT PRIMARY KEY AUTO_INCREMENT,
  escEstado VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS TP_CARRITO(
  carID INT PRIMARY KEY AUTO_INCREMENT,
  usuarioID INT NOT NULL,
  estadoCarritoID INT NOT NULL DEFAULT 1,
  carFechaCreacion DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuarioID) REFERENCES TP_USUARIO(usuID),
  FOREIGN KEY (estadoCarritoID) REFERENCES TS_ESTADO_CARRITO(escID)
);

CREATE TABLE IF NOT EXISTS TP_DETALLE_CARRITO(
  decID INT PRIMARY KEY AUTO_INCREMENT,
  carritoID INT NOT NULL,
  productoID INT NOT NULL,
  decCantidad INT NOT NULL,
  decPrecioUnitario DECIMAL(10,2) NOT NULL,
  decSubtotal DECIMAL(10,2) NOT NULL,
  FOREIGN KEY (carritoID) REFERENCES TP_CARRITO(carID),
  FOREIGN KEY (productoID) REFERENCES TP_PRODUCTO(proID),
  CHECK (decCantidad > 0),
  CHECK (decPrecioUnitario > 0),
  CHECK (decSubtotal > 0)
);

-- =========================================================
-- 11. TIPO DE ENTREGA
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_TIPO_ENTREGA(
  tenID INT PRIMARY KEY AUTO_INCREMENT,
  tenNombre VARCHAR(50) NOT NULL UNIQUE
);

-- =========================================================
-- 12. EMPRESAS DE DELIVERY
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_EMPRESA_DELIVERY(
  emdID INT PRIMARY KEY AUTO_INCREMENT,
  emdNombre VARCHAR(100) NOT NULL UNIQUE,
  emdDescripcion VARCHAR(255),
  emdEstado BOOLEAN NOT NULL DEFAULT 1
);

-- =========================================================
-- 13. ESTADO DE VENTA
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_ESTADO_VENTA(
  esvID INT PRIMARY KEY AUTO_INCREMENT,
  esvEstado VARCHAR(30) NOT NULL UNIQUE
);

-- =========================================================
-- 14. VENTA
-- =========================================================

CREATE TABLE IF NOT EXISTS TP_VENTA(
  venID INT PRIMARY KEY AUTO_INCREMENT,
  usuarioID INT NOT NULL,
  estadoVentaID INT NOT NULL DEFAULT 1,
  tipoEntregaID INT NOT NULL,
  venSubtotal DECIMAL(10,2) NOT NULL,
  venCostoDelivery DECIMAL(10,2) NOT NULL DEFAULT 0.00,
  venTotal DECIMAL(10,2) NOT NULL,
  venFechaRegistro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (usuarioID) REFERENCES TP_USUARIO(usuID),
  FOREIGN KEY (estadoVentaID) REFERENCES TS_ESTADO_VENTA(esvID),
  FOREIGN KEY (tipoEntregaID) REFERENCES TS_TIPO_ENTREGA(tenID),
  CHECK (venSubtotal >= 0),
  CHECK (venCostoDelivery >= 0),
  CHECK (venTotal > 0)
);

-- =========================================================
-- 15. DETALLE DE VENTA
-- =========================================================

CREATE TABLE IF NOT EXISTS TP_DETALLE_VENTA(
  devID INT PRIMARY KEY AUTO_INCREMENT,
  ventaID INT NOT NULL,
  productoID INT NOT NULL,
  loteID INT NOT NULL,
  devCantidad INT NOT NULL,
  devPrecioVenta DECIMAL(10,2) NOT NULL,
  devSubtotal DECIMAL(10,2) NOT NULL,
  FOREIGN KEY (ventaID) REFERENCES TP_VENTA(venID),
  FOREIGN KEY (productoID) REFERENCES TP_PRODUCTO(proID),
  FOREIGN KEY (loteID) REFERENCES TS_LOTE(lotID),
  CHECK (devCantidad > 0),
  CHECK (devPrecioVenta > 0),
  CHECK (devSubtotal > 0)
);

-- =========================================================
-- 16. ESTADO DE ENVIO / RECOJO
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_ESTADO_ENVIO(
  eseID INT PRIMARY KEY AUTO_INCREMENT,
  eseEstado VARCHAR(30) NOT NULL UNIQUE
);

-- =========================================================
-- 17. ENTREGA DE LA VENTA
-- =========================================================

CREATE TABLE IF NOT EXISTS TP_ENTREGA_VENTA(
  envID INT PRIMARY KEY AUTO_INCREMENT,
  ventaID INT NOT NULL,
  estadoEnvioID INT NOT NULL DEFAULT 1,
  empresaDeliveryID INT NULL,
  direccionUsuarioID INT NULL,

  envDniDestinatario VARCHAR(12),
  envNombresDestinatario VARCHAR(50),
  envApellidoPaternoDestinatario VARCHAR(20),
  envApellidoMaternoDestinatario VARCHAR(20),
  envTelefonoDestinatario VARCHAR(15),

  depID INT NULL,
  proID INT NULL,
  disID INT NULL,
  envDireccion VARCHAR(150),
  envReferencia VARCHAR(150),

  envAgenciaRecojo VARCHAR(150),
  envLinkAgencia VARCHAR(255),

  envFechaRecojo DATE NULL,
  envFechaLimiteRecojo DATE NULL,

  envCodigoRastreo VARCHAR(50),
  envCodigoRecojo VARCHAR(50),
  envImagenEvidencia VARCHAR(255),
  envMensajeVendedor VARCHAR(255),

  envFechaRegistro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

  FOREIGN KEY (ventaID) REFERENCES TP_VENTA(venID),
  FOREIGN KEY (estadoEnvioID) REFERENCES TS_ESTADO_ENVIO(eseID),
  FOREIGN KEY (empresaDeliveryID) REFERENCES TS_EMPRESA_DELIVERY(emdID),
  FOREIGN KEY (direccionUsuarioID) REFERENCES TS_DIRECCION(dirID),
  FOREIGN KEY (depID) REFERENCES TT_DEPARTAMENTO(depID),
  FOREIGN KEY (proID) REFERENCES TT_PROVINCIA(proID),
  FOREIGN KEY (disID) REFERENCES TT_DISTRITO(disID)
);

-- =========================================================
-- 18. METODO DE PAGO
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_METODO_PAGO(
  mpID INT PRIMARY KEY AUTO_INCREMENT,
  mpNombre VARCHAR(30) NOT NULL UNIQUE
);

-- =========================================================
-- 19. ESTADO DE PAGO
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_ESTADO_PAGO(
  espagID INT PRIMARY KEY AUTO_INCREMENT,
  espagEstado VARCHAR(30) NOT NULL UNIQUE
);

-- =========================================================
-- 20. PAGO
-- =========================================================

CREATE TABLE IF NOT EXISTS TP_PAGO(
  pagID INT PRIMARY KEY AUTO_INCREMENT,
  ventaID INT NOT NULL UNIQUE,
  metodoPagoID INT NOT NULL,
  estadoPagoID INT NOT NULL DEFAULT 1,
  pagMonto DECIMAL(10,2) NOT NULL,
  pagNumeroOperacion VARCHAR(100),
  pagImagenComprobante VARCHAR(255),
  pagFechaRegistro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (ventaID) REFERENCES TP_VENTA(venID),
  FOREIGN KEY (metodoPagoID) REFERENCES TS_METODO_PAGO(mpID),
  FOREIGN KEY (estadoPagoID) REFERENCES TS_ESTADO_PAGO(espagID),
  CHECK (pagMonto > 0)
);

-- =========================================================
-- 21. TIPO DE COMPROBANTE
-- =========================================================

CREATE TABLE IF NOT EXISTS TS_TIPO_COMPROBANTE(
  tcoID INT PRIMARY KEY AUTO_INCREMENT,
  tcoNombre VARCHAR(20) NOT NULL UNIQUE
);

-- =========================================================
-- 22. COMPROBANTE
-- =========================================================

CREATE TABLE IF NOT EXISTS TP_COMPROBANTE(
  comID INT PRIMARY KEY AUTO_INCREMENT,
  ventaID INT NOT NULL UNIQUE,
  tipoComprobanteID INT NOT NULL,
  comNumero VARCHAR(50) NOT NULL UNIQUE,
  comRuc VARCHAR(20),
  comRazonSocial VARCHAR(150),
  comFechaEmision DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (ventaID) REFERENCES TP_VENTA(venID),
  FOREIGN KEY (tipoComprobanteID) REFERENCES TS_TIPO_COMPROBANTE(tcoID)
);

CREATE TABLE IF NOT EXISTS TS_ESTADO_PROMOCION(
  esprID INT PRIMARY KEY AUTO_INCREMENT,
  esprEstado VARCHAR(20) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS TP_PROMOCION(
  promID INT PRIMARY KEY AUTO_INCREMENT,
  productoID INT NOT NULL,
  estadoPromocionID INT NOT NULL DEFAULT 1,
  promNombre VARCHAR(100) NOT NULL,
  promDescripcion VARCHAR(255),
  promPorcentaje DECIMAL(5,2) NOT NULL,
  promFechaInicio DATE NOT NULL,
  promFechaFin DATE NOT NULL,
  promFechaRegistro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

  FOREIGN KEY (productoID) REFERENCES TP_PRODUCTO(proID),
  FOREIGN KEY (estadoPromocionID) REFERENCES TS_ESTADO_PROMOCION(esprID),

  CHECK (promPorcentaje > 0 AND promPorcentaje <= 100),
  CHECK (promFechaFin >= promFechaInicio)
);

CREATE TABLE IF NOT EXISTS TS_IP_CONTROL (
    ipID INT PRIMARY KEY AUTO_INCREMENT,
    ipDireccion VARCHAR(45) NOT NULL UNIQUE,
    ipIntentos INT NOT NULL DEFAULT 0,
    ipBloqueado BOOLEAN NOT NULL DEFAULT 0,
    ipSistemaOperativo VARCHAR(50),
    ipComandoBloqueo VARCHAR(255),
    ipFechaRegistro DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    ipUltimoIntento DATETIME NULL,
    ipTiempoBloqueo DATETIME NULL
);

CREATE TABLE IF NOT EXISTS TS_AUDITORIA_SISTEMA (
    audID INT PRIMARY KEY AUTO_INCREMENT,
    usuarioID INT NULL,
    audUsuario VARCHAR(100) NULL,
    audRol VARCHAR(50) NULL,
    audAccion VARCHAR(100) NOT NULL,
    audModulo VARCHAR(50) NOT NULL,
    audDescripcion VARCHAR(255) NULL,
    audIP VARCHAR(45) NULL,
    audFecha DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (usuarioID) REFERENCES TP_USUARIO(usuID)
        ON DELETE SET NULL
        ON UPDATE CASCADE
);