// Course content is bundled with the app so navigation needs no extra network requests.
const data = import.meta.glob('./data/*/*.json', { eager: true, import: 'default' });
// Figures are inlined too, so a dropped connection can never leave a question without its figure.
const figures = import.meta.glob('./images/*/*.webp', { eager: true, import: 'default' });
export const getFigure = name => figures[`./images/${name}`];
export function getCourseData(course, file) {
  const result = data[`./data/${course}/${file}.json`];
  if (!result) throw new Error('Ders içeriği bulunamadı');
  return result;
}
