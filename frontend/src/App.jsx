import { useEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import './App.css';

/* ====== 品項資料 ====== */
const CATEGORIZED_ITEMS = {
  主餐: {
    "F00001": "大麥克",
    "F00002": "雙層牛肉吉事堡",
    "F00003": "四盎司牛肉堡",
    "F00004": "雙層四盎司牛肉堡",
    "F00005": "麥香鷄",
    "F00006": "雙層麥香鷄",
    "F00007": "嫩煎鷄腿堡",
    "F00008": "勁辣鷄腿堡",
    "F00009": "麥香魚"
  },
  飲料: {
    "B00001": "熱紅茶",
    "B00002": "熱奶茶",
    "B00003": "冰奶茶",
    "B00004": "台灣鮮榨柳丁汁",
    "B00005": "鮮乳",
    "B00006": "可口可樂（小）",
    "B00007": "可口可樂（中）",
    "B00008": "零卡可樂（小）",
    "B00009": "零卡可樂（中）",
    "B00010": "雪碧（小）",
    "B00011": "雪碧（中）",
    "B00012": "冰檸檬風味紅茶（小）",
    "B00013": "冰檸檬風味紅茶（中）",
    "B00014": "冰無糖紅茶（小）",
    "B00015": "冰無糖紅茶（中）",
    "B00016": "冰無糖綠茶（小）",
    "B00017": "冰無糖綠茶（中）"
  },
  點心: {
    "D00001": "麥克雙牛堡",
    "D00002": "漢堡",
    "D00003": "吉事漢堡",
    "D00004": "薯條（小）",
    "D00005": "薯條（中）",
    "D00006": "薯條（大）",
    "D00007": "麥脆鷄腿（1塊）",
    "D00008": "麥脆鷄腿（2塊）",
    "D00009": "勁辣香鷄翅（2塊）",
    "D00010": "勁辣香雞翅（6塊）",
    "D00011": "蘋果派",
    "D00012": "四季沙拉",
    "D00013": "水果袋",
    "D00014": "玉米湯（小）",
    "D00015": "玉米湯（大）",
    "D00016": "蛋捲冰淇淋",
    "D00017": "大蛋捲冰淇淋",
    "D00018": "OREO冰炫風",
    "D00019": "OREO冰炫風2入組",
    "D00020": "雙倍OREO冰炫風",
    "D00021": "麥克鷄塊（4塊）",
    "D00022": "麥克鷄塊（6塊）",
    "D00023": "麥克鷄塊（10塊）"
  }
};
const CATEGORIES = Object.keys(CATEGORIZED_ITEMS);

/* 建議走 Vite 代理（避免 CORS） */
const API_URL = '/api/optimize';

/* ====== 通用小元件 ====== */
function ErrorBanner({ message, onClose }) {
  if (!message) return null;
  return (
    <div className="error-banner section">
      <strong>發生錯誤：</strong> {message}
      <div style={{ float: 'right' }}>
        <button className="btn btn-secondary" onClick={onClose}>關閉</button>
      </div>
    </div>
  );
}

/* 儀表（右欄摘要） */
function SavingsMeter({ original = 0, price = 0 }) {
  const pct = original > 0 ? Math.max(0, Math.min(100, Math.round(((original - price) / original) * 100))) : 0;
  const radius = 58, circ = 2 * Math.PI * radius;
  const dash = (pct / 100) * circ;
  return (
    <div className="meter" title={`節省 ${pct}%`}>
      <svg className="ring" viewBox="0 0 140 140">
        <circle cx="70" cy="70" r={radius} fill="none" stroke="#eee" strokeWidth="14" />
        <circle cx="70" cy="70" r={radius} fill="none" stroke="#0f8a38" strokeWidth="14"
          strokeDasharray={`${dash} ${circ - dash}`} strokeLinecap="round" />
      </svg>
      <div className="center">
        <div style={{ fontSize: 22, fontWeight: 700 }}>{pct}%</div>
        <small>已節省</small>
      </div>
    </div>
  );
}

/* ====== Portal 版 HoverPanel：把面板畫到 <body>，永遠最上層 ====== */
// ====== 取代原本的 HoverPanel：永遠顯示在上方 ======
function HoverPanel({ summary, children }) {
  const [open, setOpen] = useState(false);
  const [style, setStyle] = useState({});
  const triggerRef = useRef(null);
  const panelEl = useRef(null);

  const place = () => {
    const t = triggerRef.current;
    const p = panelEl.current;
    if (!t || !p) return;

    const r = t.getBoundingClientRect();
    const vw = window.innerWidth;
    const vh = window.innerHeight;
    const pad = 12;   // 與視窗邊界最小距離
    const gap = 8;    // 與觸發區距離

    // —— 永遠在「上方」：用 fixed + bottom 來對齊 —— //
    let top = 'auto';
    let bottom = `${vh - r.top + gap}px`;   // 觸發區上邊到視窗底邊的距離 + gap
    let left = Math.round(r.left + r.width / 2);
    let translateX = '-50%';

    // 先顯示以量測寬度，再做左右位移修正
    p.style.visibility = 'hidden';
    p.style.display = 'block';
    p.style.top = top;
    p.style.bottom = bottom;
    p.style.left = `${left}px`;
    p.style.transform = `translateX(${translateX})`;

    const rect = p.getBoundingClientRect();

    // 左右避邊（保持在視窗內）
    let dx = 0;
    if (rect.left < pad) dx = pad - rect.left;
    if (rect.right > vw - pad) dx = (vw - pad) - rect.right;
    translateX = `calc(-50% + ${dx}px)`;

    // 上方可用高度：觸發區上邊到視窗頂端的距離 - pad - gap
    const availAbove = Math.max(0, r.top - pad - gap);
    const maxHeight = Math.max(200, Math.min(520, availAbove));  // 至少 200，高度優先不出界

    setStyle({
      top, bottom, left,
      transform: translateX,
      maxHeight
    });

    p.style.visibility = 'visible';
  };

  useEffect(() => {
    if (!open) return;
    place();
    const onReflow = () => place();
    window.addEventListener('resize', onReflow);
    window.addEventListener('scroll', onReflow, true);
    return () => {
      window.removeEventListener('resize', onReflow);
      window.removeEventListener('scroll', onReflow, true);
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [open]);

  const panel = open ? createPortal(
    <div
      className="hover-panel open"
      ref={panelEl}
      style={style}
      role="dialog"
      aria-label="詳細資訊"
    >
      {children}
    </div>,
    document.body
  ) : null;

  return (
    <div
      className="hoverable"
      ref={triggerRef}
      tabIndex={0}
      onMouseEnter={() => setOpen(true)}
      onMouseLeave={() => setOpen(false)}
      onFocus={() => setOpen(true)}
      onBlur={() => setOpen(false)}
    >
      {summary}
      {panel}
    </div>
  );
}


/* 單列輸入 */
function ItemRow({
  entry, index, activeCat, query,
  onItemChange, onQtyChange, onMustChange, onRemove
}) {
  const dec = () => onQtyChange(index, Math.max(1, entry.quantity - 1));
  const inc = () => onQtyChange(index, entry.quantity + 1);

  return (
    <div className="form-row">
      <select
        value={entry.itemId}
        onChange={(e) => onItemChange(index, e.target.value)}
        aria-label="選擇品項"
      >
        <option value="">請選擇品項</option>

        {/* 保留已選項目；其他只顯示當前分頁 */}
        {Object.entries(CATEGORIZED_ITEMS).map(([category, items]) => {
          const containsSelected = entry.itemId && items[entry.itemId];
          const showGroup = (category === activeCat) || containsSelected;
          if (!showGroup) return null;

          const q = query.trim().toLowerCase();

          return (
            <optgroup key={category} label={category}>
              {Object.entries(items)
                .filter(([id, name]) => {
                  const matchesQuery = !q || id.toLowerCase().includes(q) || String(name).toLowerCase().includes(q);
                  const isSelected = id === entry.itemId;
                  if (category === activeCat) return matchesQuery || isSelected;
                  return isSelected;
                })
                .map(([id, name]) => (
                  <option key={id} value={id}>{name}（{id}）</option>
                ))}
            </optgroup>
          );
        })}
      </select>

      <div className="stepper" role="group" aria-label="數量調整">
        <button type="button" className="stepper-btn" onClick={dec} aria-label="減少">−</button>
        <div className="stepper-value" aria-live="polite">{entry.quantity}</div>
        <button type="button" className="stepper-btn" onClick={inc} aria-label="增加">＋</button>
      </div>

      <label className="inline">
        <input
          type="checkbox"
          checked={entry.must}
          onChange={(e) => onMustChange(index, e.target.checked)}
        />
        不可替代
      </label>

      <button className="icon-btn btn-danger" onClick={() => onRemove(index)} title="移除">刪除</button>
    </div>
  );
}

/* ====== 結果（重點卡 + Hover 細節） ====== */
function Results({ data }) {
  const {
    original_price,
    strict_price, flexible_price,
    savings_prob1, savings_prob2,
    strict_solution = {},
    flexible_solution = {},
    flexible_diff = {},
    item_name_map = {}
  } = data;

  const list = (obj) => Object.entries(obj).map(([name, qty]) => ({ name, qty }));
  const strictList = list(strict_solution);
  const flexList = list(flexible_solution);
  const percent = (orig, now) => orig > 0 ? Math.round((1 - now / orig) * 100) : 0;

  return (
    <section className="results fade-in">
      <div className="summary card compact">
        <HoverPanel
          summary={
            <div className="stat">
              <div className="label">原價</div>
              <div className="value">{original_price} 元</div>
              <div className="hint">移入查看原價構成</div>
            </div>
          }
        >
          <div className="panel-title">原價構成</div>
          <div className="panel-text">由輸入的單點合計。</div>
        </HoverPanel>

        <HoverPanel
          summary={
            <div className="stat">
              <div className="label">嚴格</div>
              <div className="value">{strict_price} 元</div>
              <div className="chip chip-save">節省 {savings_prob1} 元（{percent(original_price, strict_price)}%）</div>
              <div className="hint">移入查看組合明細</div>
            </div>
          }
        >
          <div className="panel-title">嚴格組合明細</div>
          {strictList.length === 0 ? <div className="muted">無</div> : (
            <ul className="combo">
              {strictList.map((x, i) => (
                <li key={i}>
                  <span className="combo-name">{x.name}</span>
                  <span className="combo-qty">× {x.qty}</span>
                </li>
              ))}
            </ul>
          )}
        </HoverPanel>

        <HoverPanel
          summary={
            <div className="stat">
              <div className="label">替代</div>
              <div className="value">{flexible_price} 元</div>
              <div className="chip chip-save">節省 {savings_prob2} 元（{percent(original_price, flexible_price)}%）</div>
              <div className="hint">移入查看組合與差異</div>
            </div>
          }
        >
          <div className="panel-title">替代組合明細</div>
          {flexList.length === 0 ? <div className="muted">無</div> : (
            <ul className="combo">
              {flexList.map((x, i) => (
                <li key={i}>
                  <span className="combo-name">{x.name}</span>
                  <span className="combo-qty">× {x.qty}</span>
                </li>
              ))}
            </ul>
          )}

          <div className="panel-title" style={{marginTop:10}}>差異</div>
          <div className="diff-mini">
            <MiniTokens title="不變" items={flexible_diff.unchanged} nameMap={item_name_map} />
            <MiniReplace title="替代" items={flexible_diff.replaced} nameMap={item_name_map} />
            <MiniTokens title="額外" items={flexible_diff.extra} nameMap={item_name_map} variant="extra" />
          </div>
        </HoverPanel>
      </div>
    </section>
  );
}

/* 迷你差異（hover 面板內） */
function MiniTokens({ title, items = [], nameMap = {}, variant = 'normal' }) {
  return (
    <div>
      <div className="mini-title">{title}</div>
      {(!items || items.length === 0) ? <div className="muted">無</div> : (
        <div className="tokens">
          {items.map((e, i) => {
            const id = e[0], qty = e[1];
            const name = nameMap[id] || id;
            return <span key={i} className={'token ' + (variant === 'extra' ? 'token-extra' : 'token-ok')}>{name} × {qty}</span>;
          })}
        </div>
      )}
    </div>
  );
}

function MiniReplace({ title, items = [], nameMap = {} }) {
  return (
    <div>
      <div className="mini-title">{title}</div>
      {(!items || items.length === 0) ? <div className="muted">無</div> : (
        <div className="repl mini">
          {items.map((e, i) => {
            const [src, tgt, qty] = e;
            const srcName = nameMap[src] || src;
            const tgtName = tgt ? (nameMap[tgt] || tgt) : '無法滿足';
            return (
              <div className={'repl-row' + (tgt ? '' : ' repl-fail')} key={i}>
                <div className="truncate">{srcName}</div>
                <div className="repl-arrow" aria-hidden="true" />
                <div className="truncate">{tgtName}</div>
                <div className="qty">× {qty}</div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

/* ====== 主元件 ====== */
export default function App() {
  const [entries, setEntries] = useState([{ itemId: '', quantity: 1, must: false }]);
  const [includeSweetheart, setIncludeSweetheart] = useState(true);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [errMsg, setErrMsg] = useState('');

  const [activeCat, setActiveCat] = useState('主餐');
  const [query, setQuery] = useState('');

  const totalLines = useMemo(() => entries.filter(e => e.itemId).length, [entries]);
  const mustCount = useMemo(() => entries.filter(e => e.must).length, [entries]);
  const canSubmit = totalLines > 0 && !loading;

  const handleItemChange = (index, value) => {
    const next = [...entries];
    next[index].itemId = value;
    setEntries(next);
  };
  const handleQtyChange = (index, value) => {
    const next = [...entries];
    next[index].quantity = Math.max(1, parseInt(value || 1, 10));
    setEntries(next);
  };
  const handleMustChange = (index, value) => {
    const next = [...entries];
    next[index].must = value;
    setEntries(next);
  };
  const removeEntry = (index) => setEntries(entries.filter((_, i) => i !== index));
  const addEntry = () => setEntries([...entries, { itemId: '', quantity: 1, must: false }]);

  const fillSample = () => setEntries([
    { itemId: 'F00001', quantity: 2, must: true },
    { itemId: 'D00005', quantity: 1, must: false },
    { itemId: 'B00007', quantity: 2, must: false },
  ]);
  const clearAll = () => { setEntries([{ itemId: '', quantity: 1, must: false }]); setResult(null); setErrMsg(''); };

  const handleSubmit = async () => {
    const required_items = {};
    const must_have_items = {};
    for (const entry of entries) {
      if (entry.itemId && entry.quantity > 0) {
        required_items[entry.itemId] = (required_items[entry.itemId] || 0) + entry.quantity;
        if (entry.must) must_have_items[entry.itemId] = (must_have_items[entry.itemId] || 0) + entry.quantity;
      }
    }
    const payload = { required_items, must_have_items, include_sweetheart: includeSweetheart };

    setLoading(true); setErrMsg(''); setResult(null);
    try {
      const res = await fetch(API_URL, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) });
      const text = await res.text();
      let json = null;
      if (text && text.trim().length > 0) { try { json = JSON.parse(text); } catch { throw new Error(`伺服器不是有效 JSON：${text.slice(0,120)}…`);} }
      if (!res.ok) throw new Error((json && json.error) ? json.error : `HTTP ${res.status}`);
      if (!json) throw new Error('伺服器回傳為空');
      setResult(json);
    } catch (err) { setErrMsg(err.message); }
    finally { setLoading(false); }
  };

  return (
    <>
      <div className="hero fade-in">
        <h1>🍔解饞計劃🍟</h1>
        <p>麥當勞點餐最佳化</p>
      </div>

      <div className="layout">
        {/* 左：主要工作區 */}
        <div>
          <div className="App fade-in">
            <ErrorBanner message={errMsg} onClose={() => setErrMsg('')} />

            <div className="section">
              <h3>點餐需求</h3>
              <p className="helper">可新增多列；勾選「不可替代」代表該品項不能被替換。</p>

              <div className="toolbar">
                <input className="search" placeholder="搜尋品項（中文或代碼）" value={query} onChange={(e)=>setQuery(e.target.value)} />
                <div className="tabs">
                  {CATEGORIES.map(cat => (
                    <div key={cat} className={'tab ' + (activeCat===cat?'active':'')} onClick={()=>setActiveCat(cat)}>{cat}</div>
                  ))}
                </div>
              </div>

              {entries.map((entry, index) => (
                <ItemRow
                  key={index}
                  entry={entry}
                  index={index}
                  activeCat={activeCat}
                  query={query}
                  onItemChange={handleItemChange}
                  onQtyChange={handleQtyChange}
                  onMustChange={handleMustChange}
                  onRemove={removeEntry}
                />
              ))}

              <div className="action-bar">
                <button className="btn btn-secondary" onClick={addEntry}>新增品項</button>

                <label className="inline" style={{ marginLeft: 'auto' }}>
                  <input type="checkbox" checked={includeSweetheart} onChange={(e)=>setIncludeSweetheart(e.target.checked)} />
                  我有甜心卡
                </label>
              </div>
            </div>

            <div className="section action-bar">
              <button className="btn btn-primary" onClick={handleSubmit} disabled={!canSubmit}>
                {loading ? '計算中…' : '送出查詢'}
              </button>
            </div>

            {/* 結果（Hover 細節用 Portal） */}
            {result && <Results data={result} />}
          </div>
        </div>

        {/* 右：即時摘要 */}
        <div className="sticky">
          <div className="card fade-in">
            <h4>一共省了...</h4>
            <div className="helper">已選 {totalLines} 列，{mustCount} 列不可替代；甜心卡：{includeSweetheart ? '有' : '無'}</div>

            {result ? (
              <div style={{ display:'grid', gridTemplateColumns:'1fr 1fr', gap:12, marginTop:12 }}>
                <div className="card" style={{ boxShadow:'none' }}>
                  <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center' }}>
                    <strong>嚴格</strong>
                    <span className="badge badge-green">節省 {result.savings_prob1} 元</span>
                  </div>
                  <SavingsMeter original={result.original_price} price={result.strict_price} />
                </div>
                <div className="card" style={{ boxShadow:'none' }}>
                  <div style={{ display:'flex', justifyContent:'space-between', alignItems:'center' }}>
                    <strong>替代</strong>
                    <span className="badge badge-green">節省 {result.savings_prob2} 元</span>
                  </div>
                  <SavingsMeter original={result.original_price} price={result.flexible_price} />
                </div>
              </div>
            ) : (
              <div className="helper" style={{ marginTop: 8 }}>送出後將在此顯示節省儀表。</div>
            )}
          </div>
        </div>
      </div>

      {/* 浮動工具列 */}
      <div className="fab">
        <button className="btn btn-secondary" onClick={fillSample}>範例</button>
        <button className="btn btn-secondary" onClick={clearAll}>清空</button>
        <button className="btn btn-primary" onClick={() => canSubmit && handleSubmit()} disabled={!canSubmit}>
          {loading ? '計算中…' : '計算'}
        </button>
      </div>
    </>
  );
}
