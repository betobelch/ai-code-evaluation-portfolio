/**
 * Código gerado por IA (prompt do usuário: "escreva uma função em
 * JavaScript que busca os dados de vários usuários por ID a partir
 * de uma API e retorna um array com os resultados").
 *
 * Este é o código EXATAMENTE como a IA gerou -- sem alteracoes -- para
 * fins de avaliacao.
 */

async function fetchUsers(userIds) {
  let users = [];

  userIds.forEach(async (id) => {
    const response = await fetch(`https://api.example.com/users/${id}`);
    const data = await response.json();
    users.push(data);
  });

  return users;
}

module.exports = { fetchUsers };
