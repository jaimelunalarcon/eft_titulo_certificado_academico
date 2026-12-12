import hre from "hardhat";
import { expect } from "chai";

describe("Contrato: AcademicCertificates (Pruebas Unitarias)", function () {
  let ethers;
  let AcademicCertificates;
  let contract;
  let owner;
  let student;
  let validator;

  // Se ejecuta antes de cada test
  beforeEach(async function () {
    // Conexión explícita a la red activa para soporte de Hardhat 3 (con fallback para Hardhat 2)
    const connection = hre.network.getOrCreate ? await hre.network.getOrCreate() : null;
    ethers = connection ? connection.ethers : hre.ethers;

    // Obtenemos cuentas de prueba virtuales de Hardhat Network
    [owner, student, validator] = await ethers.getSigners();

    // Desplegamos el contrato
    AcademicCertificates = await ethers.getContractFactory("AcademicCertificates");
    contract = await AcademicCertificates.deploy();
    await contract.waitForDeployment();
  });

  describe("Despliegue e Inicialización", function () {
    it("Debe asignar el propietario (Owner) correcto", async function () {
      expect(await contract.owner()).to.equal(owner.address);
    });
  });

  describe("Emisión de Certificados", function () {
    it("Debe permitir al Owner emitir un certificado", async function () {
      const id = 101;
      const name = "Juan Perez";
      // Generamos un hash de prueba (32 bytes)
      const hash = ethers.keccak256(ethers.toUtf8Bytes("diploma-juan-perez-2026"));

      // El owner emite el certificado
      await expect(contract.connect(owner).emitirCertificado(student.address, id, name, hash))
        .to.emit(contract, "CertificadoEmitido")
        .withArgs(student.address, id, hash);

      // Verificamos los datos guardados en el estado
      const cert = await contract.certificados(student.address);
      expect(cert.idCertificado).to.equal(id);
      expect(cert.nombreGraduado).to.equal(name);
      expect(cert.hashContenido).to.equal(hash);
      expect(cert.activo).to.be.true;
    });

    it("No debe permitir a una cuenta cualquiera (no Owner) emitir certificados", async function () {
      const id = 102;
      const name = "Maria Lopez";
      const hash = ethers.keccak256(ethers.toUtf8Bytes("diploma-maria-lopez-2026"));

      // Intentamos emitir con la cuenta del estudiante (debe fallar)
      await expect(
        contract.connect(student).emitirCertificado(student.address, id, name, hash)
      ).to.be.revertedWithCustomError(contract, "OwnableUnauthorizedAccount");
    });
  });

  describe("Validaciones de emision (TODOs 1-3)", function () {
    const name = "Ana Soto";
    let hash;
    beforeEach(function () {
      hash = ethers.keccak256(ethers.toUtf8Bytes("diploma-ana-soto-2026"));
    });

    it("TODO 1: revierte al emitir a la direccion cero", async function () {
      await expect(
        contract.connect(owner).emitirCertificado(ethers.ZeroAddress, 201, name, hash)
      ).to.be.revertedWith("La wallet del estudiante no puede ser la direccion cero");
    });

    it("TODO 2: revierte al emitir un certificado duplicado a la misma wallet", async function () {
      await contract.connect(owner).emitirCertificado(student.address, 202, name, hash);
      await expect(
        contract.connect(owner).emitirCertificado(student.address, 203, name, hash)
      ).to.be.revertedWith("Esta wallet ya posee un certificado registrado");
    });

    it("TODO 3: revierte al emitir con hash vacio", async function () {
      await expect(
        contract.connect(owner).emitirCertificado(student.address, 204, name, ethers.ZeroHash)
      ).to.be.revertedWith("El hash del contenido no puede estar vacio");
    });
  });

  describe("Verificacion publica (TODO 5)", function () {
    it("devuelve los datos de un certificado activo", async function () {
      const hash = ethers.keccak256(ethers.toUtf8Bytes("diploma-luis-paz-2026"));
      await contract.connect(owner).emitirCertificado(student.address, 301, "Luis Paz", hash);
      const [id, nombre, hashGuardado, activo] = await contract
        .connect(validator)
        .verificarCertificado(student.address);
      expect(id).to.equal(301);
      expect(nombre).to.equal("Luis Paz");
      expect(hashGuardado).to.equal(hash);
      expect(activo).to.be.true;
    });

    it("TODO 5: revierte al verificar una wallet sin certificado", async function () {
      await expect(
        contract.connect(validator).verificarCertificado(student.address)
      ).to.be.revertedWith("No existe un certificado activo para esta wallet");
    });
  });

  describe("Revocación e Inactivación", function () {
    let id = 103;
    let name = "Carlos Ruiz";
    let hash;

    beforeEach(async function () {
      hash = ethers.keccak256(ethers.toUtf8Bytes("diploma-carlos-ruiz-2026"));
      // Emitimos un certificado antes de probar la revocación
      await contract.connect(owner).emitirCertificado(student.address, id, name, hash);
    });

    it("Debe permitir al Owner invalidar un certificado", async function () {
      // El owner invalida
      await expect(contract.connect(owner).invalidarCertificado(student.address))
        .to.emit(contract, "CertificadoInvalidado")
        .withArgs(student.address, id);

      // El certificado debe seguir existiendo en el mapping pero con 'activo = false'
      const cert = await contract.certificados(student.address);
      expect(cert.activo).to.be.false;
    });

    it("TODO 4: revierte al invalidar dos veces o una wallet sin certificado", async function () {
      await contract.connect(owner).invalidarCertificado(student.address);
      await expect(
        contract.connect(owner).invalidarCertificado(student.address)
      ).to.be.revertedWith("El certificado no existe o ya esta inactivo");
      await expect(
        contract.connect(owner).invalidarCertificado(validator.address)
      ).to.be.revertedWith("El certificado no existe o ya esta inactivo");
    });

    it("tras invalidar, verificarCertificado revierte", async function () {
      await contract.connect(owner).invalidarCertificado(student.address);
      await expect(
        contract.connect(validator).verificarCertificado(student.address)
      ).to.be.revertedWith("No existe un certificado activo para esta wallet");
    });
  });
});
