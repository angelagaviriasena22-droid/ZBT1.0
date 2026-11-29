export function urlImagen(
  ruta: string | null | undefined,
  carpeta: string = "destinos"
): string {
  if (!ruta) return "";

  const nombre = ruta.trim();

  // Si ya es una URL completa, se conserva.
  if (/^https?:\/\//i.test(nombre)) {
    return nombre;
  }

  // Quita las barras iniciales.
  const limpia = nombre.replace(/^\/+/, "");

  // Si la ruta ya incluye una barra (ej. carpeta/archivo), se respeta.
  if (limpia.includes("/")) {
    return `/${encodeURI(limpia)}`;
  }

  // Si no, usa la carpeta indicada por defecto.
  return `/${encodeURI(`${carpeta}/${limpia}`)}`;
}