const LIMITE_LINHAS = 200;

function criarClienteSupabase() {
  if (!window.SUPABASE_CONFIG) {
    document.getElementById("estado").textContent =
      "config.js nao encontrado. Copie config.example.js para config.js e preencha url/anonKey.";
    return null;
  }
  const { url, anonKey } = window.SUPABASE_CONFIG;
  return window.supabase.createClient(url, anonKey);
}

function formatarMoeda(valor) {
  if (valor === null || valor === undefined) return "";
  return new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" }).format(valor);
}

function renderizarLinhas(registros) {
  const corpo = document.getElementById("corpo-tabela");
  corpo.innerHTML = "";
  for (const emenda of registros) {
    const linha = document.createElement("tr");
    linha.innerHTML = `
      <td>${emenda.ano ?? ""}</td>
      <td>${emenda.nome_autor ?? ""}</td>
      <td>${emenda.tipo_emenda ?? ""}</td>
      <td>${emenda.localidade_do_gasto ?? ""}</td>
      <td>${emenda.funcao ?? ""}</td>
      <td>${emenda.subfuncao ?? ""}</td>
      <td class="valor">${formatarMoeda(emenda.valor_empenhado)}</td>
      <td class="valor">${formatarMoeda(emenda.valor_pago)}</td>
    `;
    corpo.appendChild(linha);
  }
}

async function buscarEmendas(cliente) {
  const estado = document.getElementById("estado");
  estado.textContent = "Buscando...";

  let consulta = cliente.from("emendas").select("*").limit(LIMITE_LINHAS).order("ano", { ascending: false });

  const autor = document.getElementById("filtro-autor").value.trim();
  const ano = document.getElementById("filtro-ano").value.trim();
  const funcao = document.getElementById("filtro-funcao").value.trim();
  const localidade = document.getElementById("filtro-localidade").value.trim();

  if (autor) consulta = consulta.ilike("nome_autor", `%${autor}%`);
  if (ano) consulta = consulta.eq("ano", Number(ano));
  if (funcao) consulta = consulta.ilike("funcao", `%${funcao}%`);
  if (localidade) consulta = consulta.ilike("localidade_do_gasto", `%${localidade}%`);

  const { data, error } = await consulta;

  if (error) {
    estado.textContent = `Erro ao buscar: ${error.message}`;
    return;
  }

  estado.textContent = `${data.length} registro(s) (limite de ${LIMITE_LINHAS} por busca)`;
  renderizarLinhas(data);
}

function iniciar() {
  const cliente = criarClienteSupabase();
  if (!cliente) return;

  document.getElementById("botao-buscar").addEventListener("click", () => buscarEmendas(cliente));
  buscarEmendas(cliente);
}

iniciar();
