/**
 * Versao corrigida da busca de usuarios, com as correcoes detalhadas
 * em evaluation.md.
 */

async function fetchUsers(userIds) {
  const results = await Promise.all(
    userIds.map(async (id) => {
      const response = await fetch(`https://api.example.com/users/${id}`);

      if (!response.ok) {
        throw new Error(
          `Falha ao buscar usuario ${id}: HTTP ${response.status} ${response.statusText}`
        );
      }

      return response.json();
    })
  );

  return results; // mesma ordem de userIds, garantida pelo Promise.all
}

module.exports = { fetchUsers };
