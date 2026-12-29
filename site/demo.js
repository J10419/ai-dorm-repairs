const $ = selector => document.querySelector(selector);
const key = "dorm-repairs-v1";
const rules = {
  冷氣: /冷氣|空調/, 門鎖: /鎖|鑰匙/, 照明: /照明|燈/,
  熱水器: /熱水器|沒熱水/, 水電: /水|電|插座|馬桶|排泄|淋浴/,
  網路: /網|wi-?fi/i, 家具: /床|桌|椅|櫃|家具/, 其他: /其他|牆|窗|門|蟲|噪音|垃圾|漏雨/
};
const priorities = ["高", "中", "低"];
const rows = JSON.parse(localStorage.getItem(key) || "[]");
const filter = $("#category");
for (const name of Object.keys(rules)) filter.add(new Option(name, name));

function render() {
  const body = $("tbody");
  body.replaceChildren();
  const selected = rows.filter(r => filter.value === "全部" || filter.value === r[2]);
  selected.sort((a,b) => priorities.indexOf(a[3]) - priorities.indexOf(b[3]) || a[0] - b[0]);
  for (const row of selected) {
    const tr = body.insertRow();
    row.forEach((value,i) => {
      const cell = tr.insertCell();
      cell.textContent = value;
      if (i === 3) cell.dataset.p = value;
    });
  }
  $("#empty").hidden = selected.length > 0;
}
filter.onchange = render;
render();

const desc = $("#desc");
desc.oninput = () => $("#count").textContent = [...desc.value].length + " / 300 字";
$("#create").onsubmit = event => {
  event.preventDefault();
  const text = desc.value.trim();
  const show = value => $("#msg").textContent = value;
  if (!text) return show("請輸入報修內容。");
  if ([...desc.value].length > 300) return show("描述太長，請在 300 字以內。");
  const category = Object.keys(rules).find(k => rules[k].test(text));
  if (!category) return show("請說明是什麼問題（例如：水電、網路、家具）。");
  const match = text.normalize("NFKC").match(/([ABC])\s*棟/i);
  if (!match) return show("請說明在哪一棟（例如：A棟、B棟）。");
  const building = match[1].toUpperCase() + "棟";
  const priority = /漏水|停電|跳電|冒煙|危險|受困/.test(text) ? "高" : /輕微|不急|刮痕/.test(text) ? "低" : "中";
  const n = rows.length + 1;
  rows.push([n,text,category,priority,building,"待處理"]);
  localStorage.setItem(key,JSON.stringify(rows));
  filter.value = "全部";
  render();
  show("已建立報修單 " + n + " 號：" + building + "＋" + category + "（緊急程度：" + priority + "）。維修人員將於 24 小時內聯絡。（示範）");
  $("#num").value = n;
  $("#feedback").textContent = "";
  desc.value = "";
  desc.oninput();
};

$("#edit").onsubmit = event => {
  event.preventDefault();
  const n = Number($("#num").value);
  const row = rows.find(r => r[0] === n);
  const state = $("#state").value;
  const show = value => $("#feedback").textContent = value;
  if (!row) return show("找不到 " + n + " 號報修單。");
  if (!["待處理","處理中","已完成"].includes(state)) return show("請選擇正確的狀態。");
  if (row[5] === "已完成") return show(n + " 號已完成，不能再修改。");
  row[5] = state;
  localStorage.setItem(key,JSON.stringify(rows));
  render();
  show(n + " 號狀態已改為 " + state + "。");
};
