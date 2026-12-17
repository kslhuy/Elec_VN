const paths = {
  camera: '<path d="M9 4h6l2 3h3a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2h3z"/><circle cx="12" cy="13" r="4"/>',
  menu: 'M3 5h18M3 12h18M3 19h18',
  help: '<circle cx="12" cy="12" r="9.5"/><path d="M9.2 9a2.84 2.84 0 1 1 4.7 2.1c-1.2.84-1.9 1.3-1.9 2.5M12 16.9v.1"/>',
  download: 'M12 3v12m-5-5 5 5 5-5M4 15v4a1.5 1.5 0 0 0 1.5 1.5h13A1.5 1.5 0 0 0 20 19v-4',
  x: 'M5 5l14 14M5 19 19 5',
  search: '<circle cx="10.5" cy="10.5" r="7.2"/><path d="m16 16 5 5"/>',
  expand: 'M8 4H4v4M16 4h4v4M4 16v4h4m8 0h4v-4',
  collapse: 'M4 8h4V4m8 0v4h4M4 16h4v4m8 0v-4h4',
  ruler: 'm2 15 13-13 7 7-13 13zM12 5l3 3M9 8l2 2M6 11l3 3',
  layers: 'm2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5',
  chip: '<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3"/>',
  type: 'M4 8V5h16v3M12 5v14M8 19h8',
  trace: '<circle cx="5" cy="7" r="2.4"/><circle cx="19" cy="17" r="2.4"/><path d="M5 10v7a2 2 0 1 0 4 0V7a3 3 0 1 1 6 0v4a2 2 0 1 0 4 0V4"/>',
  shield: 'M12 2c3.6 2.2 6 3 8 3v6c0 5.8-4.3 8.9-8 11-3.7-2.1-8-5.2-8-11V5c2 0 4.4-.8 8-3zM8.7 11.6l2.4 2.5 4.5-4.7',
  board: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 8h.2M7 16h.2M17 8h.2M17 16h.2" stroke-width="2.6"/>',
  check: '<circle cx="12" cy="12" r="10.5" stroke="none"/><path d="m7.4 12 3.1 3.2 6.2-6.4" fill="none" stroke="white" stroke-width="2.4"/>',
  undo: 'M3.5 4v6h6M4 10a8.5 8.5 0 1 1 1.4 7.2',
  plus: 'M4 12h16M12 4v16', minus:'M4 12h16',
  fit:'M3 9V5a2 2 0 0 1 2-2h4m6 0h4a2 2 0 0 1 2 2v4M3 15v4a2 2 0 0 0 2 2h4m6 0h4a2 2 0 0 0 2-2v-4M9 9h6v6H9z',
  focus:'M3 10V4h6m6 0h6v6M3 14v6h6m6 0h6v-6M9 12h6m-3-3v6',
  cube: 'M12 2 3 7v10l9 5 9-5V7zM3 7l9 5 9-5M12 12v10',
  top: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18"/><path fill="currentColor" opacity=".25" d="M3 4h18v5H3z"/>',
  bottom: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 15h18"/><path fill="currentColor" opacity=".25" d="M3 15h18v5H3z"/>',
  edge: '<rect x="3" y="8" width="18" height="8" rx="1.5"/><path d="M4 12h16"/>',
  rotate: 'm14 8-3-3 3-3M11 5c6 0 11 2.8 11 6.5 0 2.1-1.6 3.9-4.4 5M8 5.7C4.5 6.6 2 8.8 2 11.5 2 15.1 6.9 18 13 18m-3-3 3 3-3 3',
  pause: 'M8 5v14m8-14v14',
  left: '<rect x="5" y="2" width="14" height="20" rx="7"/><path d="M5 11h14M12 2v9"/><path d="M5 11V9a7 7 0 0 1 7-7v9Z" fill="currentColor"/>',
  right: '<rect x="5" y="2" width="14" height="20" rx="7"/><path d="M5 11h14M12 2v9"/><path d="M19 11V9a7 7 0 0 0-7-7v9Z" fill="currentColor"/>',
  scroll: '<rect x="5" y="2" width="14" height="20" rx="7"/><path d="M12 7v4" stroke-width="3"/>'
}
export function icon(name) {
  const d = paths[name]
  return `<svg class="icon" aria-hidden="true" viewBox="0 0 24 24">${d.startsWith('<') ? d : `<path d="${d}"/>`}</svg>`
}
