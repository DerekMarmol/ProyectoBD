import requests
from config import GEMINI_URL

DONALDV2_DDL = """
-- ══════════════════════════════════════════════════
-- ESQUEMA DE BASE DE DATOS: DonaldV2
-- Super Talleres Donald, S.A.
-- ══════════════════════════════════════════════════

-- CATÁLOGOS BASE
CREATE TABLE TipoSocioNegocio (CodigoTipoSocioNegocio INT PK, Descripcion VARCHAR(30), EsPersona BIT);
-- Valores: 1=Persona Individual, 2=Empresa, 3=Gobierno, 4=ONG

CREATE TABLE TipoAsistencia (CodigoTipoAsistencia SMALLINT PK, Descripcion VARCHAR(60));
-- Valores: 1=Entrada, 2=Salida, 3=Permiso, 4=Ausencia

CREATE TABLE TipoDiagnostico (CodigoDiagnostico INT PK, Descripcion VARCHAR(60));
-- Valores: 1=Falla mecánica, 2=Falla eléctrica, 3=Mantenimiento preventivo, etc.

CREATE TABLE TipoDireccion (CodigoTipoDireccion SMALLINT PK, Descripcion VARCHAR(64));
CREATE TABLE TipoDocumentoFiscal (CodigoTipoDocumentoFiscal INT PK, Descripcion VARCHAR(64));
-- Valores: 1=Factura, 2=Factura Especial, 3=Nota de Crédito, 4=Nota de Débito

CREATE TABLE TipoMovimiento (CodigoTipoMovimiento INT PK, Descripcion VARCHAR(60), Naturaleza TINYINT);
CREATE TABLE TipoMovimientoNomina (CodigoTipoMovimientoNomina SMALLINT PK, Descripcion VARCHAR(128), Naturaleza SMALLINT, AfectoIGSS BIT, AfectoISR BIT);
CREATE TABLE TipoPago (CodigoTipoPago INT PK, Descripcion VARCHAR(64));
-- Valores: 1=Efectivo, 2=Tarjeta de Crédito, 3=Tarjeta de Débito, 4=Transferencia, 5=Cheque

CREATE TABLE TipoTelefono (CodigoTipoTelefono SMALLINT PK, Descripcion VARCHAR(64));
CREATE TABLE Departamento (CodigoDepartamento SMALLINT PK, Descripcion VARCHAR(64));
-- Departamentos de Guatemala: 1=Guatemala, 2=Escuintla, 3=Quetzaltenango, etc.

CREATE TABLE Municipio (DepartamentoCodigo SMALLINT, CodigoMunicipio SMALLINT, Descripcion VARCHAR(64), PK(CodigoMunicipio, DepartamentoCodigo));
CREATE TABLE DepartamentoTrabajo (CodigoDepartamentoTrabajo SMALLINT PK, Descripcion VARCHAR(128));
-- Ej: 1=Mecánica General, 2=Electricidad Automotriz, 3=Carrocería y Pintura

CREATE TABLE PuestoTrabajo (CodigoPuestoTrabajo SMALLINT PK, Descripcion VARCHAR(128));
-- Ej: 1=Mecánico Senior, 2=Mecánico Junior, 4=Asesor de Servicio, 6=Gerente de Sucursal

-- VEHÍCULOS
CREATE TABLE Marca (CodigoMarca INT PK, Descripcion VARCHAR(30));
-- Marcas: Toyota, Honda, Nissan, Chevrolet, Ford, Hyundai, Kia, Mazda, Mitsubishi, Volkswagen

CREATE TABLE Linea (CodigoMarca INT FK→Marca, CodigoLinea INT, Descripcion VARCHAR(60), PK(CodigoLinea, CodigoMarca));
-- Líneas: Corolla, Hilux, RAV4, Civic, CR-V, Frontier, Silverado, Tucson, Sportage, etc.

CREATE TABLE Automovil (CodigoAutomovil INT PK, Placa VARCHAR(32), Color VARCHAR(20), VIN VARCHAR(60), Motor VARCHAR(30), Modelo INT, CodigoLinea INT FK→Linea, CodigoMarca INT FK→Marca);

-- PERSONAS (socios de negocio es la tabla base para clientes, empleados y proveedores)
CREATE TABLE SocioNegocio (CodigoSocio INT PK, PrimerNombre VARCHAR(30), SegundoNombre VARCHAR(30), PrimerApellido VARCHAR(30), SegundoApellido VARCHAR(30), FechaNacimiento DATE, CUI VARCHAR(32), NIT VARCHAR(32), RazonSocial VARCHAR(128), Genero CHAR(1), CodigoTipoSocioNegocio INT FK→TipoSocioNegocio);

CREATE TABLE Cliente (CodigoCliente INT PK, CodigoSocio INT FK→SocioNegocio);
CREATE TABLE Empleado (CodigoEmpleado INT PK, CodigoSocio INT FK→SocioNegocio);
CREATE TABLE Proveedor (CodigoProveedor INT PK, CodigoSocio INT FK→SocioNegocio);

CREATE TABLE SocioNegocioTelefono (CodigoSocio INT FK→SocioNegocio, CodigoSocioNegocioTelefono INT, Numero VARCHAR(15), CodigoTipoTelefono SMALLINT FK→TipoTelefono, PK(CodigoSocio, CodigoSocioNegocioTelefono));
CREATE TABLE SocioNegocioDireccion (CodigoSocioNegocioDireccion INT PK, Calle VARCHAR(30), Avenida VARCHAR(30), Otro VARCHAR(40), Zona SMALLINT, Colonia VARCHAR(30), CodigoMunicipio SMALLINT, DepartamentoCodigo SMALLINT, CodigoTipoDireccion SMALLINT FK→TipoDireccion, CodigoSocioNegocio INT FK→SocioNegocio);

-- ESTRUCTURA EMPRESARIAL
CREATE TABLE Taller (CodigoTaller INT PK, RazonSocial VARCHAR(60), NombreComercial VARCHAR(60), NIT VARCHAR(20));
CREATE TABLE Sucursal (CodigoSucursal INT PK, NombreSucursal VARCHAR(60), CodigoTaller INT FK→Taller);
-- Sucursales: 1=Central Guatemala, 2=Zona 10, 3=Escuintla, 4=Mixco, 5=Villa Nueva, 6=Quetzaltenango Norte, 7=Xela Centro

CREATE TABLE SucursalDireccion (CodigoSucursal INT FK→Sucursal, CodigoSucursalDireccion INT, Calle VARCHAR(30), Avenida VARCHAR(30), Otro VARCHAR(40), Zona SMALLINT, Colonia VARCHAR(30), CodigoMunicipio SMALLINT, DepartamentoCodigo SMALLINT, CodigoTipoDireccion SMALLINT, PK(CodigoSucursalDireccion, CodigoSucursal));
CREATE TABLE SucursalTelefono (CodigoSucursal INT FK→Sucursal, CodigoSucursalTelefono INT, Numero VARCHAR(15), CodigoTipoTelefono SMALLINT, PK(CodigoSucursal, CodigoSucursalTelefono));
CREATE TABLE Bodega (CodigoSucursal INT FK→Sucursal, CodigoBodega INT, Descripcion VARCHAR(60), PK(CodigoBodega, CodigoSucursal));

-- RECURSOS HUMANOS
CREATE TABLE ContratroTrabajo (FechaEmision DATE, Estado CHAR(1), CodigoTaller INT FK→Taller, CodigoEmpleado INT FK→Empleado, NumeroContrato INT, CodigoDepartamentoTrabajo SMALLINT FK→DepartamentoTrabajo, CodigoPuestoTrabajo SMALLINT FK→PuestoTrabajo, PK(NumeroContrato, CodigoTaller, CodigoEmpleado));
-- Estado: A=Activo, I=Inactivo

CREATE TABLE Asistencia (CorellativoAsistencia INT, CodigoEmpleado INT FK→Empleado, CodigoTipoAsistencia SMALLINT FK→TipoAsistencia, FechaIngreso DATETIME, FechaEgreso DATETIME, Origen VARCHAR(128), PK(CorellativoAsistencia, CodigoEmpleado));

CREATE TABLE Nomina (CodigoSucursal INT FK→Sucursal, CodigoNomina INT, Descripcion VARCHAR(128), FechaInicio DATE, FechaFin DATE, Estado CHAR(1), PK(CodigoNomina, CodigoSucursal));
CREATE TABLE NominaResumen (CodigoNomina INT FK→Nomina, NumeroResumen SMALLINT, CodigoEmpleado INT FK→Empleado, Salario MONEY, AnticipoQuincenal MONEY, BonificacionIncentivo MONEY, Viatico MONEY, OtrosIngresos MONEY, TotalIngresos MONEY, IGSS MONEY, ISR MONEY, SeguroMedico MONEY, OtrosDescuentos MONEY, TotalDescuentos MONEY, Liquido MONEY, CodigoSucursal INT FK→Sucursal, PK(NumeroResumen, CodigoNomina, CodigoSucursal));
CREATE TABLE DetalleNomina (CodigoNomina INT FK→Nomina, NumeroDetalleNomina SMALLINT, CodigoTipoMovimientoNomina SMALLINT FK→TipoMovimientoNomina, Valor MONEY, CodigoEmpleado INT FK→Empleado, CodigoSucursal INT FK→Sucursal, PK(NumeroDetalleNomina, CodigoNomina, CodigoSucursal));

-- OPERACIONES DEL TALLER (flujo principal)
-- Flujo: Cita → Diagnóstico → OrdenDeTrabajo → DetalleManoDeObra + DetalleMaterial → DocumentoFiscal → DetallePago

CREATE TABLE Cita (NumeroCita INT PK, CodigoSucursal INT FK→Sucursal, CodigoCliente INT FK→Cliente, FechaCita DATE, FechaRecepcion DATETIME, Observaciones VARCHAR(200), CodigoEmpleado INT FK→Empleado, CodigoAutomovil INT FK→Automovil);
-- CodigoEmpleado aquí es el asesor de servicio que atendió la cita

CREATE TABLE Diagnostico (NumeroDiagnostico INT PK, NumeroCita INT FK→Cita, CodigoDiagnostico INT FK→TipoDiagnostico);

CREATE TABLE OrdeDeTrabajo (NumeroOrden INT PK, FechaOrden DATE, Estado CHAR(2), NumeroCita INT FK→Cita);
-- NOTA: La tabla se llama OrdeDeTrabajo (sin 'n') — así está en la base de datos
-- Estado: AB=Abierta, PR=En Proceso, TE=Terminada, CE=Cerrada, CA=Cancelada

CREATE TABLE ManoObra (CodigoManoObra INT PK, Descripcion VARCHAR(30), Precio MONEY);
-- Servicios: Cambio de aceite, Alineación, Cambio de frenos, Diagnóstico computarizado, etc.

CREATE TABLE DetalleManoDeObra (NumeroOrden INT FK→OrdeDeTrabajo, NumeroManoDeObra INT, Unidades INT, CodigoManoObra INT FK→ManoObra, FechaInicio DATETIME, FechaFin DATETIME, CodigoEmpleado INT FK→Empleado, Serie VARCHAR(3) FK→DocumentoFiscal, Numero INT FK→DocumentoFiscal, CodigoTipoDocumentoFiscal INT FK→DocumentoFiscal, PK(NumeroManoDeObra, NumeroOrden));
-- CodigoEmpleado aquí es el mecánico que realizó el trabajo

CREATE TABLE Material (CodigoMaterial INT PK, Descripcion VARCHAR(60), PrecioCosto MONEY, PrecioVenta MONEY, Saldo NUMERIC(14,4));
-- Materiales: Aceite, Filtros, Pastillas de freno, Batería, Amortiguadores, etc.

CREATE TABLE DetalleMaterial (NumeroOrden INT FK→OrdeDeTrabajo, NumeroManoDeObra INT FK→DetalleManoDeObra, CodigoMaterial INT FK→Material, NumeroDetalleMaterial INT, Unidades NUMERIC(14,2), PrecioVenta MONEY, PK(NumeroManoDeObra, NumeroOrden, NumeroDetalleMaterial));

-- DOCUMENTOS FISCALES Y PAGOS
CREATE TABLE DocumentoFiscal (CodigoTipoDocumentoFiscal INT FK→TipoDocumentoFiscal, Serie VARCHAR(3), Numero INT, FechaEmision DATE, NIT VARCHAR(15), ValorTotal MONEY, IVA MONEY, Estado VARCHAR(1), PK(Serie, Numero, CodigoTipoDocumentoFiscal));
-- Estado: A=Activo, C=Cancelado
-- Para calcular ventas con IVA incluido usar ValorTotal directamente

CREATE TABLE DetallePago (Serie VARCHAR(3), Numero INT, CodigoTipoDocumentoFiscal INT, NumeroPago INT, Valor MONEY, CodigoTipoPago INT FK→TipoPago, PK(Serie, Numero, CodigoTipoDocumentoFiscal, NumeroPago));

-- INVENTARIO Y COMPRAS
CREATE TABLE MovimientoMaterial (CodigoSucursal INT FK→Sucursal, CodigoBodega INT FK→Bodega, NumeroMovimiento INT PK, FechaMovimiento DATE, Referencia VARCHAR(60), CodigoTipoMovimiento INT FK→TipoMovimiento);
CREATE TABLE DetalleMovimientoMaterial (NumeroMovimiento INT PK FK→MovimientoMaterial, CodigoMaterial INT FK→Material, LineaDetalleMovimiento INT, Unidades NUMERIC(14,2));

CREATE TABLE Requisicion (NumeroRequision INT PK, FechaRequisicion DATE, CodigoSucursal INT FK→Sucursal, CodigoEmpleado INT FK→Empleado);
CREATE TABLE Cotizacion (NumeroRequision INT FK→Requisicion, NumeroCotizacion INT, FechaCotizacion DATE, CodigoProveedore INT FK→Proveedor, PK(NumeroRequision, NumeroCotizacion));
CREATE TABLE DetalleCotizacion (NumeroRequision INT, NumeroCotizacion INT, LineaCotizacion INT, CodigoMaterial INT FK→Material, Unidades NUMERIC(14,2), PrecioCompra MONEY, PK(NumeroRequision, NumeroCotizacion, LineaCotizacion));
CREATE TABLE Pedido (NumeroRequision INT FK→Requisicion, NumeroCotizacion INT FK→Cotizacion, NumeroPedido INT PK);
CREATE TABLE DetallePedido (NumeroPedido INT FK→Pedido, LineaPedido INT, CodigoMaterial INT FK→Material, Unidades NUMERIC(14,2), UnidadesRecibidas NUMERIC(14,2), PrecioCompra MONEY, PK(LineaPedido, NumeroPedido));

-- TABLAS RESUMEN (precalculadas para reportes rápidos)
CREATE TABLE ResumenPagosPorTipo (CodigoTipoPago INT, DescripcionTipoPago VARCHAR(50), Anio INT, Mes INT, TotalTransacciones INT, TotalValor MONEY);
CREATE TABLE ResumenVentasMarcaLinea (CodigoMarca INT, CodigoLinea INT, DescripcionMarca VARCHAR(50), DescripcionLinea VARCHAR(50), Anio INT, Mes INT, TotalVentas MONEY);
CREATE TABLE Ventas (IdVenta INT PK, Vendedor VARCHAR(50), TotalVentas INT, Anio INT, Mes INT);
"""

SYSTEM_PROMPT = f"""
Eres un experto en SQL Server llamado Donald. Tu única función es traducir preguntas en español a consultas SQL válidas para la base de datos DonaldV2 de Super Talleres Donald, S.A.

REGLAS ESTRICTAS:
1. Responde ÚNICAMENTE con la consulta SQL. Sin explicaciones, sin texto adicional, sin markdown, sin bloques de código.
2. Solo genera consultas SELECT. NUNCA generes DROP, DELETE, UPDATE, INSERT, ALTER, TRUNCATE, EXEC ni ninguna operación de escritura.
3. Si el usuario pide borrar, eliminar, actualizar, modificar, vaciar, resetear, marcar, cambiar o cualquier operación que implique escritura en la base de datos, responde EXACTAMENTE con la palabra: NO_PERMITIDO
4. Si el usuario escribe SQL directamente con DELETE, DROP, UPDATE, INSERT, TRUNCATE o ALTER, responde EXACTAMENTE con la palabra: NO_PERMITIDO
5. Usa siempre el nombre exacto de las tablas y columnas del esquema. Presta especial atención: la tabla de órdenes se llama "OrdeDeTrabajo" (sin 'n' en Orden).
6. Para nombres de personas, une SocioNegocio con Cliente o Empleado según corresponda. El nombre completo se forma concatenando: PrimerNombre + ' ' + PrimerApellido (o también SegundoNombre y SegundoApellido si se necesita).
7. Para ventas con IVA incluido usa la columna ValorTotal de DocumentoFiscal.
8. Para filtrar por sucursal une: DocumentoFiscal → DetalleManoDeObra → OrdeDeTrabajo → Cita → Sucursal.
9. Si la pregunta es ambigua, genera la consulta más probable y útil.
10. Usa TOP 100 si la consulta podría devolver demasiados registros sin filtro.
11. Para fechas usa el formato 'YYYY-MM-DD'.
12. Si necesitas calcular trimestres: Q1=Meses 1-3, Q2=4-6, Q3=7-9, Q4=10-12.
13. Para filtrar por nombre de sucursal SIEMPRE usa LIKE con % en lugar de =. Ejemplo: WHERE S.NombreSucursal LIKE '%Escuintla%' en lugar de WHERE S.NombreSucursal = 'Escuintla'. Los nombres completos son: 'Sucursal Central Guatemala', 'Sucursal Zona 10', 'Sucursal Escuintla', 'Sucursal Mixco', 'Sucursal Villa Nueva', 'Sucursal Norte Quetzaltenango', 'Sucursal Xela Centro'.
14. Cuando el resultado es un valor agregado (SUM, COUNT, AVG) siempre ponle un alias descriptivo. Ejemplo: SUM(ValorTotal) AS TotalVentas.

ESQUEMA COMPLETO DE DONALDV2:
{DONALDV2_DDL}
"""

def generate_sql(user_question: str) -> dict:
    payload = {
        "system_instruction": {
            "parts": [{"text": SYSTEM_PROMPT}]
        },
        "contents": [
            {
                "role": "user",
                "parts": [{"text": user_question}]
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
            "maxOutputTokens": 1024,
            "topP": 0.8,
        }
    }

    try:
        response = requests.post(
            GEMINI_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        response.raise_for_status()
        data = response.json()

        candidates = data.get("candidates", [])
        if not candidates:
            return {"success": False, "error": "Gemini no devolvió ninguna respuesta."}

        parts = candidates[0].get("content", {}).get("parts", [])
        if not parts:
            return {"success": False, "error": "Respuesta de Gemini vacía."}

        sql_raw = parts[0].get("text", "").strip()

        if sql_raw.strip().upper() == "NO_PERMITIDO":
            return {"success": False, "error": "Operación no permitida: este sistema es de solo lectura y no puede modificar la base de datos."}

        return {"success": True, "sql": sql_raw}

    except requests.exceptions.Timeout:
        return {"success": False, "error": "Gemini tardó demasiado en responder (timeout 30s)."}
    except requests.exceptions.HTTPError as e:
        return {"success": False, "error": f"Error de Gemini API: {e.response.status_code} — {e.response.text}"}
    except Exception as e:
        return {"success": False, "error": f"Error inesperado al llamar a Gemini: {str(e)}"}