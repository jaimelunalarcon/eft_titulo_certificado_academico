# Frontend React — DApp de Certificados Académicos

Interfaz de la EFT: tres roles sobre el contrato `AcademicCertificates` —
**Institución** (emite/invalida, solo owner), **Egresado** (ve su credencial) y
**Verificador** (consulta pública sin wallet ni gas).

## Puesta en marcha (demo local completa)

```bash
# Terminal 1 — nodo local + contrato (desde la raíz del repo)
npm install
npm run compile
npx hardhat node

# Terminal 2 — despliegue (desde la raíz)
npx hardhat run deploy.js --network localhost
# → copia la "Dirección del contrato" que imprime

# Terminal 3 — frontend
cd frontend
npm install
npm run dev
```

Abre http://localhost:5173, pega la dirección del contrato en la DApp y conecta
MetaMask apuntando a `Hardhat Localhost (127.0.0.1:8545, chainId 31337)` con la
primera cuenta del nodo (esa cuenta es el owner/institución).

> Alternativa rápida: despliega en Remix VM o Sepolia y pega esa dirección.
> También puedes fijarla en `frontend/.env` como `VITE_CONTRACT_ADDRESS`.

## Qué demuestra cada vista

| Vista | Función del contrato | Rol |
|---|---|---|
| Verificar | `verificarCertificado` (`view`, sin gas) | Empleador / público |
| Emitir | `emitirCertificado` (tx firmada, solo owner) | Institución |
| Invalidar | `invalidarCertificado` (tx firmada, solo owner) | Institución |
| Mi credencial | `verificarCertificado(miWallet)` | Egresado |
| Actividad | eventos `CertificadoEmitido` / `CertificadoInvalidado` | Auditoría pública |

El hash del diploma se calcula en el navegador (Keccak-256 del contenido);
en producción se hashea el PDF y el documento jamás viaja a la cadena
(ver `docs/ARQUITECTURA.md`).
