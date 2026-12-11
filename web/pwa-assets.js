export const OFFLINE_CACHE='chi-public-shell-v26-4';
export const OFFLINE_PREFIX='chi-public-shell-';
export const PUBLIC_ASSETS=Object.freeze([
 '/', '/app.js','/core.js','/styles.css','/charts.js','/map-core.js','/global-map.js',
 '/environmental-scenario-core.js','/environmental-scenario-view.js','/environmental-scenario-workspace.js','/climate-trend-core.js','/climate-trend-view.js','/climate-trend-workspace.js','/multi-site-core.js','/multi-site-workspace.js','/climate-history-core.js','/climate-history-view.js','/climate-history-workspace.js','/research-core.js','/research-workspace.js','/evidence-core.js','/evidence-workspace.js','/research-pipeline.js','/research-copilot-core.js','/research-copilot.js',
 '/decision-core.js','/decision-workspace.js','/institution-preview-core.js','/institution-preview.js',
 '/workspace-nav.js','/pwa.js','/pwa-assets.js','/manifest.webmanifest','/icons/chi.svg',
 '/data/evidence.json','/data/world-land.json','/vendor/uPlot.iife.min.js','/vendor/uPlot.min.css'
]);
export function publicAsset(url,method,origin){
 const u=new URL(url);
 return method==='GET'&&u.origin===origin&&!u.search&&!u.hash&&PUBLIC_ASSETS.includes(u.pathname);
}
