// ABI minimo (human-readable, ethers v6) de src/AcademicCertificates.sol
export const ABI = [
  "function owner() view returns (address)",
  "function emitirCertificado(address studentWallet, uint256 idCertificado, string nombreGraduado, bytes32 hashContenido)",
  "function invalidarCertificado(address studentWallet)",
  "function verificarCertificado(address studentWallet) view returns (uint256 idCertificado, string nombreGraduado, bytes32 hashContenido, bool activo)",
  "function certificados(address) view returns (uint256 idCertificado, string nombreGraduado, bytes32 hashContenido, bool activo)",
  "event CertificadoEmitido(address indexed studentWallet, uint256 idCertificado, bytes32 hashContenido)",
  "event CertificadoInvalidado(address indexed studentWallet, uint256 idCertificado)",
];
