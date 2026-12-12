# Registro Inmutable de Títulos Académicos

**Asignatura:** Fundamentos de Blockchain (BCY0010) — DUOC UC  
**Evaluación:** Evaluación Final Transversal (EFT)

---

## Resumen de la evaluación

Proyecto EFT que resuelve la **verificación pública de títulos académicos** con un smart contract en Ethereum (EVM) y una DApp React + MetaMask.

| Aspecto | Qué se entregó |
|---|---|
| **Problema** | Verificar un título hoy es lento, falsificable y poco trazable (oficios / PDF sin vigencia pública). |
| **Solución** | Registro on-chain (folio + hash Keccak-256 + flag `activo`) + datos del diploma off-chain + firma de la institución con wallet. |
| **Contrato** | `AcademicCertificates.sol`: emitir / invalidar (solo owner) y verificar (público). OpenZeppelin `Ownable` + `ReentrancyGuard`. 5 validaciones + **11 tests** Hardhat. |
| **DApp** | React + ethers.js: roles Institución, Egresado y Verificador (consulta sin wallet ni gas). |
| **Arquitectura** | Sin token fungible ni DAO; sin oráculos (el emisor firma el hecho). Multisig y SBT como fase 2. |
| **Normativa** | Ley N° 19.628 (hash / off-chain vs. derecho al olvido) y Ley N° 21.542 (custodia multisig si escala a infraestructura crítica). |
| **Defensa** | Presentación NABC ~5 min + informe técnico §1.1–1.7. |

**Flujo demostrado:** la institución emite → cualquiera verifica → solo el owner revoca (revocación lógica; el historial queda en eventos).

### Entregables en el repo

| Entregable | Ubicación |
|---|---|
| Smart contract + tests | [`src/`](./src/), [`test/`](./test/) |
| Frontend DApp | [`frontend/`](./frontend/) |
| Arquitectura | [`docs/ARQUITECTURA.md`](./docs/ARQUITECTURA.md) |
| Informe DOCX | [`docs/Informe_EFT_Registro_Titulos_Academicos.docx`](./docs/Informe_EFT_Registro_Titulos_Academicos.docx) |
| Presentación NABC + guion | [`docs/Presentacion_EFT_NABC_5min.pptx`](./docs/Presentacion_EFT_NABC_5min.pptx), [`docs/GUION_PRESENTACION_5MIN.md`](./docs/GUION_PRESENTACION_5MIN.md) |
| Evidencias de la demo | [`evidencias/`](./evidencias/) |
| Guía Remix | [`infra/DeployRemixGuide.md`](./infra/DeployRemixGuide.md) |

Ponderación EFT (según pauta del curso): **encargo grupal 20 %** · **defensa individual 80 %**.

---

## Estructura del proyecto

* **[`src/`](./src/):** contrato Solidity con las 5 validaciones (wallet no nula, sin duplicados, hash no vacío, revocación y verificación con control de estado).
* **[`frontend/`](./frontend/):** DApp React + ethers.js + MetaMask.
* **[`docs/`](./docs/):** arquitectura, informe, presentación y guías.
* **[`evidencias/`](./evidencias/):** capturas de despliegue, emisión, verificación, revocación, tests y actividad.
* **[`infra/`](./infra/):** despliegue paso a paso en Remix IDE.
* **[`test/`](./test/):** pruebas unitarias Hardhat (11 passing).

---

## Cómo correr la demo local

**Requisitos:** Node.js 18+ (LTS recomendado).

```bash
# Terminal 1 — nodo
npm install
npx hardhat node

# Terminal 2 — despliegue (copia la dirección del contrato)
npx hardhat run deploy.js --network localhost

# Terminal 3 — frontend
cd frontend && npm install && npm run dev
```

Abre http://localhost:5173, pega la dirección del contrato y conecta MetaMask a **Hardhat Localhost** (`127.0.0.1:8545`, chainId `31337`).

```bash
npm run compile   # compilar contrato
npm test          # 11 pruebas unitarias
```

Detalle del front: [`frontend/README.md`](./frontend/README.md). Paso a paso de la demo: [`docs/PASO_A_PASO_DEMO.md`](./docs/PASO_A_PASO_DEMO.md).

### Despliegue alternativo (Remix)

Compilador Solidity `0.8.20+`, OpenZeppelin vía imports npm en Remix. Guía: [`infra/DeployRemixGuide.md`](./infra/DeployRemixGuide.md).

---

## Enlaces

* [Remix IDE](https://remix.ethereum.org/)
* [OpenZeppelin Contracts](https://docs.openzeppelin.com/)
* [Ley N° 19.628 (BCN)](https://www.bcn.cl/leychile/navegar?idNorma=141505)
