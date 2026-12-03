// Chạy trong tab cafef.vn bằng Claude in Chrome. Trước khi dán, thay __TU__, __DEN__ (MM/DD/YYYY), __MA__, __RO__ (chuỗi mã cách nhau dấu cách).
// Kết quả: window.__KQ gồm dòng "P|ma|dd/mm/yyyy|mo|cao|thap|dong|kl" (giá gốc, nghìn đồng) và "K|dd/mm/yyyy|khoi_ngoai_rong_ro_VN30_ty".
// Chờ window.__xong === true rồi đọc từng phần: window.__KQ.slice(0,900), slice(900,1800), ...
window.TU = '__TU__'; window.DEN = '__DEN__'; window.MA = '__MA__'.split(' '); window.RO = '__RO__'.split(' ');
window.__xong = false; window.__KQ = '';
(async () => {
  const U = '/du-lieu/Ajax/PageNew/DataHistory/';
  const q = async (f, s) => { for (let k = 0; k < 3; k++) { try { const r = await fetch(U + f + '?Symbol=' + s + '&StartDate=' + TU + '&EndDate=' + DEN + '&PageIndex=1&PageSize=30'); return ((await r.json()).Data || {}).Data || []; } catch (e) { await new Promise(r => setTimeout(r, 700)); } } return []; };
  const out = [];
  for (const s of MA) for (const x of await q('PriceHistory.ashx', s))
    out.push(['P', s, x.Ngay, x.GiaMoCua, x.GiaCaoNhat, x.GiaThapNhat, x.GiaDongCua, x.KhoiLuongKhopLenh].join('|'));
  const kn = {};
  for (const s of RO) for (const x of await q('GDKhoiNgoai.ashx', s)) kn[x.Ngay] = (kn[x.Ngay] || 0) + (x.GTDGRong || 0) / 1e9;
  for (const d in kn) out.push(['K', d, kn[d].toFixed(1)].join('|'));
  window.__KQ = out.join('\n'); window.__xong = true;
})();
'bat dau';
