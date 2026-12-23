// foto reali da Wikipedia: una per ogni tappa
const M = [
  ["Unisphere", "Unisphere"],
  ["Flushing:", "Flushing, Queens"],
  ["Pepsi", "Pepsi-Cola sign"],
  ["Radio City", "Radio City Music Hall"],
  ["grandi firme", "Fifth Avenue"],
  ["Oculus", "World Trade Center station (PATH)"],
  [
    "Atterraggio|In aeroporto|^Decollo|bagagli",
    "John F. Kennedy International Airport",
  ],
  ["Mezzanotte|attesa nel|perimetro", "Times Square Ball"],
  ["Times Square by", "Times Square"],
  ["Cena veloce|Check-in", "Times Square"],
  ["Bryant", "Bryant Park"],
  ["Grand Central", "Grand Central Terminal"],
  ["Edge", "Edge (observation deck)"],
  ["Vessel", "Vessel (structure)"],
  ["Patrizio", "St. Patrick's Cathedral (Midtown Manhattan)"],
  ["Top of the Rock", "30 Rockefeller Plaza"],
  ["Rockefeller", "Rockefeller Center"],
  ["Hell's", "Hell's Kitchen, Manhattan"],
  ["Traghetto gratis", "Staten Island Ferry"],
  ["Toro", "Charging Bull"],
  ["Battery", "The Battery (Manhattan)"],
  ["Statua", "Statue of Liberty"],
  ["Ellis", "Ellis Island"],
  ["Bowling", "Bowling Green (New York City)"],
  ["9/11", "National September 11 Memorial & Museum"],
  ["Wall Street", "Wall Street"],
  ["elicottero", "Downtown Manhattan Heliport"],
  ["Ponte di Brooklyn", "Brooklyn Bridge"],
  ["DUMBO", "Dumbo, Brooklyn"],
  ["Broadway", "Broadway theatre"],
  ["125th", "125th Street (Manhattan)"],
  ["Apollo", "Apollo Theater"],
  ["Abyssinian", "Abyssinian Baptist Church"],
  ["Strivers", "Strivers' Row"],
  ["Sylvia", "Sylvia's Restaurant of Harlem"],
  ["Central Park", "Central Park"],
  ["High Line", "High Line"],
  ["Little Island", "Little Island at Pier 55"],
  ["Chelsea Market", "Chelsea Market"],
  ["Greenwich", "Washington Square Park"],
  ["SoHo", "SoHo, Manhattan"],
  ["Intrepid", "Intrepid Museum"],
  ["Pier 78", "West Midtown Ferry Terminal"],
  ["Empire", "Empire State Building"],
  ["Macy", "Macy's Herald Square"],
  ["Koreatown", "Koreatown, Manhattan"],
  ["Madison", "Madison Square Park"],
  ["Chrysler", "Chrysler Building"],
  [".", "Midtown Manhattan"],
];
const ART = [
  ["Pepsi", "pepsi"],
  ["Radio City", "radio"],
  ["grandi firme", "negozi"],
  ["Oculus", "oculus"],
  ["Vessel", "vessel"],
  ["Mezzanotte|attesa nel|perimetro", "capodanno"],
  ["Atterraggio|aeroporto|Decollo|bagagli|JFK", "aereo"],
  ["Traghetto", "traghetto"],
  ["Toro", "toro"],
  ["Wall Street(?!.*Pranzo)", "wallstreet"],
  ["Colazione|Pranzo|Cena|Brunch|Chelsea Market|Sylvia", "cibo"],
  ["Ponte di Brooklyn", "ponte"],
  ["Statua", "statua"],
  ["9/11", "memoriale"],
  ["elicottero", "elicottero"],
  ["Broadway|Apollo", "teatro"],
  ["hotel|albergo", "hotel"],
  ["Patrizio|Abyssinian", "chiesa"],
  ["Park|High Line|Little Island|Pier", "parco"],
  ["SoHo|Macy", "negozi"],
  ["Times Square", "capodanno"],
  ["Grand Central|Strivers", "wallstreet"],
  [".", "edificio"],
];
// illustrazione locale: sempre disponibile, anche senza internet
export function artFor(t) {
  return `img/art/${ART.find(([k]) => new RegExp(k, "i").test(t))[1]}.svg`;
}
const cache = {};
export function wikiTitle(t) {
  return M.find(([k]) => new RegExp(k, "i").test(t))[1];
}
export function wikiPhoto(title) {
  return (cache[title] ??= fetch(
    "https://en.wikipedia.org/api/rest_v1/page/summary/" +
      encodeURIComponent(title.replaceAll(" ", "_")),
  )
    .then((r) => (r.ok ? r.json() : null))
    .then((j) => j?.thumbnail?.source || null)
    .catch(() => null));
}
