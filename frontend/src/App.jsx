import { useCallback, useEffect, useMemo, useState } from "react";
import { BrowserProvider, Contract, JsonRpcProvider, ethers } from "ethers";
import { ABI } from "./abi.js";

const ENV_ADDRESS = import.meta.env.VITE_CONTRACT_ADDRESS || "";
// Direccion determinista del primer despliegue en un nodo Hardhat recien iniciado
const DEMO_CONTRACT = "0x5FbDB2315678afecb367f032d93F642f64180aa3";
// Account #1 de Hardhat: el egresado de la demo guiada
const DEMO_STUDENT = "0x70997970C51812dc3A010C7d01b50e0d17dc79C8";
const RPC_URL = import.meta.env.VITE_RPC_URL || "https://rpc.sepolia.org";
const short = (a) => (a ? `${a.slice(0, 6)}…${a.slice(-4)}` : "—");

function friendlyError(e) {
  const code = e?.code ?? e?.info?.error?.code;
  const raw = (
    e?.shortMessage ||
    e?.reason ||
    (e?.info?.error?.message ?? e?.message ?? "Error desconocido")
  ).replace(/^execution reverted: /, "");
  if (code === 4001 || /user rejected/i.test(raw))
    return "Rechazaste la solicitud en MetaMask (o cerraste su ventana). Haz clic en Conectar MetaMask y presiona «Conectar» en la ventana de MetaMask.";
  if (code === -32002 || /already pending/i.test(raw))
    return "MetaMask ya tiene una solicitud abierta esperando respuesta. Abre el ícono de MetaMask en tu navegador y completa o cancela esa solicitud; después vuelve a intentar.";
  if (/could not coalesce/i.test(raw))
    return "MetaMask no logró comunicarse con la red («could not coalesce»). Causa típica: el nodo Hardhat está apagado. Revisa que la Terminal 1 siga corriendo «npx hardhat node», que MetaMask esté en Hardhat Localhost y recarga la página.";
  if (/No se detectó MetaMask/i.test(raw)) return raw;
  return raw;
}

function CredentialCard({ cert, wallet }) {
  if (!cert) return null;
  return (
    <div className="credential">
      <div className="credential-top">
        <span>🎓 Certificado académico</span>
        <span className={cert.activo ? "badge ok" : "badge off"}>
          {cert.activo ? "● VIGENTE" : "● REVOCADO"}
        </span>
      </div>
      <h3>{cert.nombreGraduado}</h3>
      <dl>
        <dt>Folio</dt><dd>#{cert.idCertificado}</dd>
        <dt>Wallet egresado</dt><dd className="mono">{wallet}</dd>
        <dt>Hash del diploma (Keccak-256)</dt><dd className="mono break">{cert.hashContenido}</dd>
      </dl>
      <p className="hint">Compara este hash con el del PDF: si el documento fue alterado, no coincidirá.</p>
    </div>
  );
}

export default function App() {
  const [tab, setTab] = useState("verificar");
  const [account, setAccount] = useState("");
  const [network, setNetwork] = useState("");
  const [owner, setOwner] = useState("");
  const [address, setAddress] = useState(
    () => localStorage.getItem("contractAddress") || ENV_ADDRESS
  );
  const [status, setStatus] = useState(null); // {type, msg}
  const [busy, setBusy] = useState(false);

  // Formularios
  const [emit, setEmit] = useState({ wallet: "", folio: "", nombre: "", contenido: "", hash: "" });
  const [verifyWallet, setVerifyWallet] = useState("");
  const [verifyResult, setVerifyResult] = useState(null);
  const [verifyError, setVerifyError] = useState(null); // {type: 'revoked'|'inexistente'|'error', cert?, msg?}
  const [myError, setMyError] = useState(null);
  const [revokeWallet, setRevokeWallet] = useState("");
  const [myCert, setMyCert] = useState(null);
  const [activity, setActivity] = useState([]);

  const isOwner = owner && account && owner.toLowerCase() === account.toLowerCase();
  const validAddress = useMemo(() => ethers.isAddress(address), [address]);

  const readContract = useCallback(() => {
    if (!ethers.isAddress(address)) return null;
    const provider = window.ethereum
      ? new BrowserProvider(window.ethereum)
      : new JsonRpcProvider(RPC_URL);
    return new Contract(address, ABI, provider);
  }, [address]);

  const writeContract = useCallback(async () => {
    if (!window.ethereum) throw new Error("Instala MetaMask para firmar transacciones.");
    if (!ethers.isAddress(address)) throw new Error("Configura primero la dirección del contrato.");
    const provider = new BrowserProvider(window.ethereum);
    const signer = await provider.getSigner();
    return new Contract(address, ABI, signer);
  }, [address]);

  const [isContract, setIsContract] = useState(null); // null=sin revisar, true/false tras getCode

  const refreshOwner = useCallback(async () => {
    const c = readContract();
    if (!c) { setOwner(""); setIsContract(null); return; }
    try {
      // getCode devuelve "0x" si la direccion es una wallet comun (EOA) y
      // bytecode si es un contrato. Esto evita el error clasico de pegar la
      // wallet del owner (0xf39F...) en vez del contrato (0x5FbD...).
      const provider = c.runner;
      const code = await provider.getCode(address);
      setIsContract(code !== "0x");
      if (code === "0x") { setOwner(""); return; }
      setOwner(await c.owner());
    } catch { setOwner(""); setIsContract(null); }
  }, [readContract, address]);

  useEffect(() => { refreshOwner(); }, [refreshOwner]);
  useEffect(() => { localStorage.setItem("contractAddress", address); }, [address]);

  useEffect(() => {
    if (!window.ethereum) return;
    const onAccounts = (accs) => setAccount(accs[0] || "");
    window.ethereum.request({ method: "eth_accounts" }).then(onAccounts).catch(() => {});
    window.ethereum.on?.("accountsChanged", onAccounts);
    return () => window.ethereum.removeListener?.("accountsChanged", onAccounts);
  }, []);

  async function connect() {
    try {
      if (!window.ethereum) throw new Error("No se detectó MetaMask. Instálala para operar como institución o egresado (verificar no la requiere).");
      // Directo contra MetaMask (sin pasar por ethers): pedir cuentas y cadena
      // con eth_requestAccounts/eth_chainId evita el error "could not coalesce"
      // que ethers puede lanzar al agrupar peticiones contra el proveedor.
      const accs = await window.ethereum.request({ method: "eth_requestAccounts" });
      if (!accs?.length) throw new Error("MetaMask no devolvió ninguna cuenta. Desbloquéalo e intenta de nuevo.");
      setAccount(accs[0]);
      const chainHex = await window.ethereum.request({ method: "eth_chainId" });
      const chainId = parseInt(chainHex, 16);
      const netName = chainId === 31337 ? "Hardhat Localhost" : chainId === 11155111 ? "Sepolia" : "chainId";
      setNetwork(`${netName} (${chainId})`);
      setStatus({ type: "ok", msg: `Wallet conectada: ${accs[0]}` });
      refreshOwner();
    } catch (e) { setStatus({ type: "err", msg: friendlyError(e) }); }
  }

  async function changeAccount() {
    try {
      // Revoca el permiso de conexion de este sitio para que MetaMask vuelva
      // a preguntar QUE cuenta quieres conectar (y no reutilice la anterior).
      await window.ethereum.request({
        method: "wallet_revokePermissions",
        params: [{ eth_accounts: {} }],
      });
    } catch { /* versiones antiguas de MetaMask pueden no soportarlo */ }
    setAccount("");
    setMyCert(null);
    connect();
  }

  async function switchToLocalhost() {
    try {
      if (!window.ethereum) throw new Error("No se detectó MetaMask.");
      try {
        await window.ethereum.request({ method: "wallet_switchEthereumChain", params: [{ chainId: "0x7a69" }] });
      } catch (e) {
        if (e.code !== 4902) throw e;
        await window.ethereum.request({
          method: "wallet_addEthereumChain",
          params: [{ chainId: "0x7a69", chainName: "Hardhat Localhost", rpcUrls: ["http://127.0.0.1:8545"], nativeCurrency: { name: "Ether", symbol: "ETH", decimals: 18 } }],
        });
      }
      setStatus({ type: "ok", msg: "MetaMask ahora está en Localhost 8545 (la red del nodo Hardhat). Vuelve a comprobar la dirección del contrato." });
      setTimeout(refreshOwner, 600);
    } catch (e) { setStatus({ type: "err", msg: friendlyError(e) }); }
  }

  async function runTx(label, fn) {
    setBusy(true); setStatus({ type: "info", msg: `${label}: firma la transacción en MetaMask…` });
    try {
      const tx = await fn();
      setStatus({ type: "info", msg: `${label}: enviada (${tx.hash}). Esperando confirmación…` });
      await tx.wait();
      setStatus({ type: "ok", msg: `${label}: confirmada ✅ Tx ${tx.hash}` });
      refreshOwner();
    } catch (e) { setStatus({ type: "err", msg: `${label}: ${friendlyError(e)}` }); }
    finally { setBusy(false); }
  }

  // Hash automático desde el contenido del diploma (lo que en producción sería el PDF)
  const computedHash = useMemo(() => {
    if (emit.hash.trim()) return emit.hash.trim();
    if (!emit.contenido.trim()) return "";
    return ethers.keccak256(ethers.toUtf8Bytes(emit.contenido));
  }, [emit.hash, emit.contenido]);

  async function onEmit(e) {
    e.preventDefault();
    const c = await writeContract().catch((err) => { setStatus({ type: "err", msg: friendlyError(err) }); return null; });
    if (!c) return;
    if (!ethers.isAddress(emit.wallet)) return setStatus({ type: "err", msg: "Wallet del egresado inválida." });
    if (!/^0x[0-9a-fA-F]{64}$/.test(computedHash)) return setStatus({ type: "err", msg: "Falta el hash del diploma: escribe el contenido o pega un bytes32." });
    runTx("Emitir certificado", () => c.emitirCertificado(emit.wallet, BigInt(emit.folio), emit.nombre, computedHash));
  }

  async function onVerify(target, mine = false) {
    const wallet = (target ?? verifyWallet).trim();
    if (!ethers.isAddress(wallet)) {
      // Solo panel local bajo el input, sin alerta global duplicada
      if (!mine) setVerifyError({ type: "error", msg: "La dirección ingresada no es una wallet válida: deben ser 42 caracteres (0x + 40), sin puntos suspensivos ni espacios." });
      return;
    }
    const c = readContract();
    if (!c) return setStatus({ type: "err", msg: "Configura primero la dirección del contrato." });
    setBusy(true);
    if (!mine) { setVerifyResult(null); setVerifyError(null); }
    else { setMyCert(null); setMyError(null); }
    try {
      const [idCertificado, nombreGraduado, hashContenido, activo] = await c.verificarCertificado(wallet);
      const cert = { idCertificado: idCertificado.toString(), nombreGraduado, hashContenido, activo };
      if (mine) setMyCert(cert); else setVerifyResult(cert);
      setStatus({ type: "ok", msg: `Certificado vigente para ${short(wallet)}.` });
    } catch (e) {
      // verificarCertificado revierte igual para "revocado" y "nunca emitido";
      // el mapping conserva el historial y permite distinguirlos.
      try {
        const raw = await c.certificados(wallet);
        const payload = raw[0] !== 0n
          ? { type: "revoked", cert: { idCertificado: raw[0].toString(), nombreGraduado: raw[1], hashContenido: raw[2], activo: false } }
          : { type: "inexistente" };
        if (mine) setMyError(payload); else setVerifyError(payload);
      } catch {
        const payload = { type: "error", msg: friendlyError(e) };
        if (mine) setMyError(payload); else setVerifyError(payload);
      }
    } finally { setBusy(false); }
  }

  async function onRevoke(e) {
    e.preventDefault();
    const c = await writeContract().catch((err) => { setStatus({ type: "err", msg: friendlyError(err) }); return null; });
    if (!c) return;
    runTx("Invalidar certificado", () => c.invalidarCertificado(revokeWallet.trim()));
  }

  async function loadActivity() {
    const c = readContract();
    if (!c) return setStatus({ type: "err", msg: "Configura primero la dirección del contrato." });
    setBusy(true);
    try {
      const provider = c.runner;
      const latest = await provider.getBlockNumber();
      const from = Math.max(0, latest - 10000);
      const [emitted, revoked] = await Promise.all([
        c.queryFilter(c.filters.CertificadoEmitido(), from, latest),
        c.queryFilter(c.filters.CertificadoInvalidado(), from, latest),
      ]);
      const rows = [
        ...emitted.map((ev) => ({ tipo: "Emitido", wallet: ev.args[0], folio: ev.args[1].toString(), block: ev.blockNumber, tx: ev.transactionHash })),
        ...revoked.map((ev) => ({ tipo: "Invalidado", wallet: ev.args[0], folio: ev.args[1].toString(), block: ev.blockNumber, tx: ev.transactionHash })),
      ].sort((a, b) => b.block - a.block);
      setActivity(rows);
      setStatus({ type: "ok", msg: rows.length ? `${rows.length} evento(s) en los últimos 10.000 bloques.` : "Sin eventos recientes en esta red/contrato." });
    } catch (e) { setStatus({ type: "err", msg: friendlyError(e) }); }
    finally { setBusy(false); }
  }

  return (
    <div className="page">
      <header>
        <div>
          <p className="eyebrow">EFT BCY0010 · Fundamentos de Blockchain</p>
          <h1>Registro Inmutable de Títulos Académicos</h1>
          <p className="sub">DApp sobre <code>AcademicCertificates.sol</code>: emisión y verificación de diplomas</p>
        </div>
        <div className="walletbox">
          {account ? (
            <>
              <span className="badge ok">● {short(account)}</span>
              <span className="badge">{isOwner ? "Rol: Institución (owner)" : "Rol: Egresado / verificador"}</span>
              {network && <span className="badge">{network}</span>}
              <button onClick={changeAccount}>🔄 Cambiar cuenta</button>
            </>
          ) : (
            <button onClick={connect}>🦊 Conectar MetaMask</button>
          )}
        </div>
      </header>

      <section className="card config">
        <label>
          Dirección del contrato desplegado
          <input className="mono" placeholder="0x… (despliega con Remix o Hardhat y pégala aquí)"
            value={address} onChange={(e) => setAddress(e.target.value.trim())} />
        </label>
        <p><button type="button" onClick={switchToLocalhost}>🔀 Cambiar MetaMask a Localhost 8545</button></p>
        <p className="hint">
          {!validAddress &&
            "Pega aquí la dirección que dice «Dirección del contrato» al desplegar (ej. 0x5FbD…). NO es tu wallet de MetaMask ni la cuenta que desplegó (ej. 0xf39F…): esa es una cuenta, no el contrato."}
          {validAddress && isContract === false &&
            <span className="warn-inline">⚠️ Esa dirección es una wallet/cuenta, no un contrato (no tiene código en esta red). Revisa: ¿pegaste la cuenta que desplegó en vez del contrato? ¿Está MetaMask en la red Localhost 8545?{" "}
              <button type="button" onClick={() => setAddress(DEMO_CONTRACT)}>Usar el contrato de la demo ({short(DEMO_CONTRACT)})</button>
            </span>}
          {validAddress && isContract === true &&
            <>✅ Contrato detectado en esta red. Owner (institución): <span className="mono">{owner || "…"}</span></>}
          {validAddress && isContract === null &&
            "Comprobando si la dirección es un contrato en la red conectada…"}
        </p>
      </section>

      {status && <div className={`status ${status.type}`}>{status.msg}</div>}

      <nav className="tabs">
        <button className={tab === "verificar" ? "active" : ""} onClick={() => setTab("verificar")}>🔍 Verificar (público)</button>
        <button className={tab === "emitir" ? "active" : ""} onClick={() => setTab("emitir")}>🏛️ Emitir (institución)</button>
        <button className={tab === "invalidar" ? "active" : ""} onClick={() => setTab("invalidar")}>⛔ Invalidar</button>
        <button className={tab === "mio" ? "active" : ""} onClick={() => setTab("mio")}>🎓 Mi credencial</button>
        <button className={tab === "actividad" ? "active" : ""} onClick={() => setTab("actividad")}>📜 Actividad</button>
      </nav>

      {tab === "verificar" && (
        <section className="card">
          <h2>Verificar un título</h2>
          <p className="hint">Consulta pública de solo lectura: no consume gas ni requiere wallet. Es la vista del empleador/reclutador.</p>
          <div className="row">
            <input className="mono grow" placeholder="Wallet del egresado (0x…)" value={verifyWallet} onChange={(e) => { setVerifyWallet(e.target.value); setVerifyError(null); setVerifyResult(null); }} />
            <button disabled={busy} onClick={() => onVerify()}>Verificar</button>
            <button type="button" disabled={busy} onClick={() => { setVerifyWallet(DEMO_STUDENT); onVerify(DEMO_STUDENT); }}>Usar egresado de la demo</button>
          </div>
          <p className="hint">La wallet completa tiene 42 caracteres. Si copias la versión cortada ({short(DEMO_STUDENT)}) con los puntos suspensivos, no es válida.</p>
          <CredentialCard cert={verifyResult} wallet={verifyWallet} />
          {verifyError?.type === "revoked" && (
            <>
              <div className="invalid-result">
                <h3>⛔ Certificado revocado</h3>
                <p>Esta wallet <strong>tuvo</strong> un certificado, pero la institución lo invalidó
                  (folio #{verifyError.cert.idCertificado}, {verifyError.cert.nombreGraduado}). El registro
                  histórico permanece en la cadena, pero <strong>ya no es válido</strong> para acreditar el título.</p>
                <p className="mono break">Wallet consultada: {verifyWallet}</p>
              </div>
              <CredentialCard cert={verifyError.cert} wallet={verifyWallet} />
            </>
          )}
          {verifyError?.type === "inexistente" && (
            <div className="invalid-result">
              <h3>⛔ Sin certificado registrado</h3>
              <p>No existe ningún certificado emitido para esta wallet en este contrato.
                Revisa que la dirección esté completa y correcta, y que estés consultando la red y el contrato donde se emitió.</p>
              <p className="mono break">Wallet consultada: {verifyWallet}</p>
            </div>
          )}
          {verifyError?.type === "error" && (
            <div className="invalid-result">
              <h3>⚠️ No se pudo verificar</h3>
              <p>{verifyError.msg}</p>
              <p className="mono break">Wallet consultada: {verifyWallet}</p>
            </div>
          )}
        </section>
      )}

      {tab === "emitir" && (
        <section className="card">
          <h2>Emitir certificado</h2>
          {!isOwner && <p className="warn">⚠️ Solo la wallet owner (institución) puede emitir. {account ? "Tu wallet conectada no es el owner." : "Conecta MetaMask con la cuenta que desplegó el contrato."}</p>}
          <form onSubmit={onEmit} className="form">
            <label>Wallet del egresado<input className="mono" required placeholder="0x…" value={emit.wallet} onChange={(e) => setEmit({ ...emit, wallet: e.target.value })} /></label>
            <label>Folio / ID del certificado<input required type="number" min="1" placeholder="101" value={emit.folio} onChange={(e) => setEmit({ ...emit, folio: e.target.value })} /></label>
            <label>Nombre del graduado<input required placeholder="Juan Pérez" value={emit.nombre} onChange={(e) => setEmit({ ...emit, nombre: e.target.value })} /></label>
            <label>Contenido del diploma (se hashea en tu navegador, no viaja a la cadena)
              <textarea rows="2" placeholder="Ej.: Diploma — Juan Pérez — Ing. en Informática — DUOC UC — 2026" value={emit.contenido} onChange={(e) => setEmit({ ...emit, contenido: e.target.value })} /></label>
            <label>…o pega directamente el hash bytes32<input className="mono" placeholder="0x + 64 hex (opcional, tiene prioridad)" value={emit.hash} onChange={(e) => setEmit({ ...emit, hash: e.target.value })} /></label>
            {computedHash && <p className="hint">Hash Keccak-256 a registrar: <span className="mono break">{computedHash}</span></p>}
            <button disabled={busy || !isOwner}>Firmar y emitir con MetaMask</button>
          </form>
        </section>
      )}

      {tab === "invalidar" && (
        <section className="card">
          <h2>Invalidar certificado</h2>
          <p className="hint">Revocación lógica: el historial no se borra de la cadena, pero <code>activo = false</code> hace que toda verificación futura revierta. Uso: error administrativo o fraude comprobado.</p>
          {!isOwner && <p className="warn">⚠️ Solo el owner puede invalidar.</p>}
          <form onSubmit={onRevoke} className="row">
            <input className="mono grow" required placeholder="Wallet del egresado (0x…)" value={revokeWallet} onChange={(e) => setRevokeWallet(e.target.value)} />
            <button disabled={busy || !isOwner}>Invalidar</button>
          </form>
        </section>
      )}

      {tab === "mio" && (
        <section className="card">
          <h2>Mi credencial</h2>
          {account ? (
            <>
              <p className="hint">Wallet conectada: <span className="mono">{account}</span></p>
              <button disabled={busy} onClick={() => onVerify(account, true)}>Consultar mi certificado</button>
              <CredentialCard cert={myCert} wallet={account} />
              {myError?.type === "revoked" && (
                <>
                  <div className="invalid-result">
                    <h3>⛔ Tu certificado está revocado</h3>
                    <p>La institución invalidó tu título (folio #{myError.cert.idCertificado}, {myError.cert.nombreGraduado}).
                      El registro histórico permanece en la cadena, pero <strong>ya no es válido</strong> para acreditarlo.</p>
                  </div>
                  <CredentialCard cert={myError.cert} wallet={account} />
                </>
              )}
              {myError?.type === "inexistente" && (
                <div className="invalid-result">
                  <h3>⛔ Sin certificado registrado</h3>
                  <p>Esta wallet no tiene un título emitido en este contrato. Si te titularon, puede haberse registrado en otra wallet o en otro contrato/institución.</p>
                </div>
              )}
              {myError?.type === "error" && (
                <div className="invalid-result">
                  <h3>⚠️ No se pudo consultar</h3>
                  <p>{myError.msg}</p>
                </div>
              )}
            </>
          ) : <p className="warn">Conecta MetaMask con la wallet de egresado para ver tu credencial.</p>}
        </section>
      )}

      {tab === "actividad" && (
        <section className="card">
          <h2>Actividad on-chain (eventos)</h2>
          <p className="hint">Eventos <code>CertificadoEmitido</code> / <code>CertificadoInvalidado</code>: la pista de auditoría pública del registro.</p>
          <button disabled={busy} onClick={loadActivity}>Cargar actividad reciente</button>
          {activity.length > 0 && (
            <table>
              <thead><tr><th>Evento</th><th>Wallet</th><th>Folio</th><th>Bloque</th><th>Tx</th></tr></thead>
              <tbody>{activity.map((r, i) => (
                <tr key={i}><td>{r.tipo === "Emitido" ? "✅" : "⛔"} {r.tipo}</td><td className="mono">{short(r.wallet)}</td><td>#{r.folio}</td><td>{r.block}</td><td className="mono">{short(r.tx)}</td></tr>
              ))}</tbody>
            </table>
          )}
        </section>
      )}

      <footer>
        <p>Arquitectura: registro on-chain + datos off-chain · sin token fungible ni DAO (multisig en producción) · sin oráculos: el emisor firma el hecho. Detalle en <code>docs/ARQUITECTURA.md</code>.</p>
      </footer>
    </div>
  );
}
