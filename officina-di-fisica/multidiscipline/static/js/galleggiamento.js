import { param } from '/js/banchi/misure.js';

// The installed experiment already solves the submerged percentage in water.
// Derive the two volumes from that same result for the open and guided bench.
export function withBlockVolume(model) {
  return {
    ...model,
    params: [...model.params, param('volume', 'Volume totale del blocco', 'cm³', 50, 1000, 50, 450)],
    readings(parameters, solution, time) {
      const submerged = parameters.volume * solution.y / 100;
      return [...model.readings(parameters, solution, time),
        ['Volume immerso', submerged, 'cm³'],
        ['Volume emerso', parameters.volume - submerged, 'cm³'],
        ['Densità dell’acqua', 1000, 'kg/m³']];
    },
  };
}
