# Evidencias de la demo — inventario COMPLETO ✅

Todas las evidencias técnicas del checklist están capturadas y archivadas en esta carpeta.
Datos verificados por consulta directa al nodo local (bloque 4).

## Registro on-chain

Contrato: `0x5FbDB2315678afecb367f032d93F642f64180aa3` · Owner: `0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266`
Despliegue: bloque 1 · tx `0x1aa1e48cab19fdd3c28239b3a5b15eadf0a5a38aaf7d4d38aeb9f657be788f7` · gas 707.163

| Folio | Egresado | Wallet | Hash Keccak-256 | Estado final |
|---|---|---|---|---|
| 101 | Jaime Luna Alarcón | `0x70997970C51812dc3A010C7d01b50e0d17dc79C8` | `0x8127d8b722aa5d7277c9d414ff58ffb25e0376ba2cb1e3c3020a66569efceda2` | ✅ ACTIVO |
| 102 | Ginger araya Oro | `0x3C44CdDdB6a900fa2b585dd299e03d12FA4293BC` | `0xd3421dcc044e65e567e73e84a06751971c346cf4c1ca4ed7188b455253a7ff37` | ⛔ REVOCADO |

| Evento | Bloque | Tx | Gas usado |
|---|---|---|---|
| Emitido #101 (Jaime) | 2 | `0x8b9196ffb881cfc0ee5d7a47f9066d168de5d7523b5463ac5219c9b6a479b192` | 119.097 |
| Emitido #102 (Ginger) | 3 | `0xbbc6573d8c3e6ab484453f74981a3b475cf6c247d79b433871d1050e78ad874a` | 119.049 |
| Invalidado #102 (Ginger) | 4 | `0x41f2ae57365f572efd000b6ba387809d2300698cfe4109dd4ab568fe89017122` | 30.472 |

## Capturas (todas ✅)

| Archivo | Qué prueba |
|---|---|
| `01-02_contrato_detectado_y_rol_institucion.jpg` | Contrato detectado ✅ + owner + rol Institución con el diseño final |
| `03-04_emision_y_firma_ginger.png` | Formulario de emisión (folio 102) + MetaMask pidiendo la firma |
| `05_verificacion_jaime_vigente.png` | Verificación pública del folio 101 VIGENTE |
| `06_mi_credencial_jaime.jpg` | Vista del egresado con su credencial |
| `07_certificado_revocado_ginger.png` | Panel "Certificado revocado" + tarjeta REVOCADO tras invalidar |
| `07a_invalidacion_ginger_confirmada.png` | Transacción de invalidación confirmada (tx visible) |
| `08_actividad_eventos.png` | Auditoría: Emitido #101, Emitido #102, Invalidado #102 con bloques y tx |
| `09_tests_11_passing.png` | Suite completa: 11 tests passing |
| `10_nodo_llamada_owner.png` | Nodo procesando despliegue y llamada `owner` |
| `11_despliegue_contrato.png` | Despliegue exitoso con dirección del contrato |
| `12_emision_duplicada_rechazada.png` | El contrato rechaza emitir un 2º certificado a una wallet que ya tiene ("Esta wallet ya posee un certificado registrado") |
| `13_verificacion_ginger_vigente.jpg` | Segundo egresado verificado VIGENTE (antes de su revocación) |
| `14_metamask_institucion_localhost.png` | MetaMask en red Hardhat Localhost con la cuenta institución |
| `15_rol_egresado.jpg` | Cambio de rol: misma app, cuenta egresado conectada |

## Notas de calidad

- Las capturas están con el diseño final (header azul noche, menú-barra, panel revocado).
- Ninguna captura expone llaves privadas ni frase semilla. ✅
- Estado final ideal para presentar: Jaime (101) vigente, Ginger (102) revocada como caso de estudio.
