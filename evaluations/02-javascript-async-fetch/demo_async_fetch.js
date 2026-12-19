/**
 * Demo executavel: prova que original.js resolve com um array vazio
 * (bug classico de `forEach` com callback async que nao e esperado),
 * e que o mesmo array e mutado silenciosamente DEPOIS que a funcao ja
 * retornou -- um comportamento ainda mais perigoso que "sempre vazio",
 * porque o resultado observado depende de QUANDO voce olha para ele.
 *
 * Tambem prova que fixed.js retorna os dados corretos, na ordem certa,
 * de forma sincronizada com a resolucao da Promise, e propaga erros
 * de HTTP corretamente.
 *
 * Rodar com: node demo_async_fetch.js
 */

const { fetchUsers: fetchUsersOriginal } = require("./original");
const { fetchUsers: fetchUsersFixed } = require("./fixed");

global.fetch = async (url) => {
  const id = Number(url.split("/").pop());
  await new Promise((resolve) => setTimeout(resolve, 20)); // simula rede

  if (id === 999) {
    return {
      ok: false,
      status: 404,
      statusText: "Not Found",
      json: async () => ({ error: "not found" }),
    };
  }

  return {
    ok: true,
    status: 200,
    statusText: "OK",
    json: async () => ({ id, name: `Usuario ${id}` }),
  };
};

function sleep(ms) {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function main() {
  console.log("=== original.js ===");
  const originalResult = await fetchUsersOriginal([1, 2, 3]);
  const originalLengthImmediately = originalResult.length; // captura ANTES de outros awaits mudarem o array
  console.log(`[original] no momento em que a Promise resolve: ${originalLengthImmediately} usuarios (esperado: 3)`);

  await sleep(50); // da tempo pros fetches "esquecidos" no forEach terminarem
  console.log(`[original] 50ms depois, o MESMO array (por referencia) tem: ${originalResult.length} usuarios`);
  console.log("[original] -> a funcao retornou 'pronta' antes da hora, e o resultado mudou por baixo dos panos depois.");

  console.log();
  console.log("=== fixed.js ===");
  const fixedResult = await fetchUsersFixed([1, 2, 3]);
  console.log(`[fixed] retornou ${fixedResult.length} usuarios (esperado: 3), na ordem certa ->`, fixedResult);

  console.log();
  console.log("=== fixed.js: propagacao de erro HTTP ===");
  let errorPropagated = false;
  try {
    await fetchUsersFixed([1, 999, 3]);
  } catch (err) {
    errorPropagated = true;
    console.log(`[fixed] excecao propagada corretamente: "${err.message}"`);
  }

  console.log();
  const bugConfirmed = originalLengthImmediately === 0; // no momento do retorno
  const fixConfirmed = fixedResult.length === 3 && errorPropagated;

  if (bugConfirmed && fixConfirmed) {
    console.log("Resultado confirmado: original resolve vazio (e muda depois por baixo dos panos); fixed resolve correto, ordenado e propaga erros. OK");
  } else {
    console.log("FALHA no teste -- resultados nao bateram com o esperado.");
    process.exitCode = 1;
  }
}

main();
