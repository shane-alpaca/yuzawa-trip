// 行程資料：改這個檔案就能更新網站。以下全是虛構的範例，做新行程時整份換掉。
// 日本地點用 G('日文店名 地名')，韓國地點用 N('韓文店名')
const G = q => 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(q);
const N = q => 'https://map.naver.com/p/search/' + encodeURIComponent(q);
// S(時間, 地點, 一句說明, 地圖網址, [點開後的細節], 'key' = 標「重要」)
const S = (t, n, s, map, more, key) => ({ t, n, s, map, more: more || [], key: key === 'key' });

window.TRIP = {
  id: 'sample',             // 每趟換一個：打勾記錄用它區分，同一個 github.io 帳號下的網站共用儲存空間
  title: '首爾滑雪範例',     // index.html 的 <title> 也要改成一樣
  start: '2027-01-10',      // 第一天
  updated: '2027/1/3',
  homeLabel: '回家',         // 最後一天沒有住宿時顯示

  // [項目, 說明, 網址或 '', guides 的代號（可省略）]
  todo: [
    ['入境登記', '出發前三天內完成，截圖存手機', 'https://example.com/'],
    ['旅平險＋不便險', '大雪警報發布前就要投保', '', 'ins'],
    ['eSIM', '4 天上網', '']
  ],
  guides: {
    ins: {
      button: '保險怎麼買', title: '保險怎麼買', lead: '每個人各自投保，保期涵蓋整趟。',
      sections: [['要有的保障', ['海外突發疾病', '意外醫療實支實付']], ['注意', ['以各家官網條款為準']]],
      links: [['範例保險公司', 'https://example.com/']]
    }
  },
  pack: [
    ['城市', '發熱衣、羽絨外套、圍巾手套'],
    ['滑雪', '排汗內層、防水手套 2 雙、雪鏡']
  ],
  // [選單短名, 完整名稱, 網址]，沒有就刪掉
  links: [['雪場整理', '雪場比較表', 'https://example.com/']],

  stayNote: '兩間都訂好了。',
  // color：sky / lime / orange，同一區的日子和住宿用同一色
  hotels: [
    { name: '範例飯店 明洞', color: 'sky', kicker: '連住兩晚', nights: '1/10–1/11（2 晚）', points: ['地鐵站走路 3 分'], note: '15:00 入住', map: N('명동역') },
    { name: '範例度假村', color: 'lime', kicker: '雪場旁', nights: '1/12（1 晚）', points: ['含早餐', '走路到纜車'], note: '含早餐', map: N('용평리조트') }
  ],

  // notice：當天公告，最重要的放第一則。wx.slope 有填時會取代城市溫度顯示
  days: [
    {
      id: 'd1', short: '抵達・明洞', date: '1/10', dow: '日', area: '仁川 → 首爾', color: 'sky', hotel: 0, img: 'd1',
      notice: [['入境', '先截圖入境登記 QR code'], ['晚餐', '週日部分店家休息，前一天再查']],
      wx: { sky: '晴', t: '首爾 1°/-8°', rain: '10%', wear: '發熱衣＋毛衣＋羽絨外套' },
      steps: [
        S('14:00', '抵達仁川機場', '入境、領行李', N('인천국제공항 제1여객터미널'), ['買交通卡', '換少量韓元']),
        S('15:30', '機場快線 → 首爾站', '約 1 小時', N('서울역'), ['轉 4 號線到明洞']),
        S('18:00', '晚餐', '已訂 4 位', N('명동교자 본점'), ['吃完可以逛明洞夜市'], 'key')
      ],
      eat: ['刀削麵', '夜市小吃']
    },
    {
      id: 'd2', short: '景福宮', date: '1/11', dow: '一', area: '首爾', color: 'sky', hotel: 0,
      notice: [['休館', '週二休館，今天有開']],
      wx: { sky: '多雲', t: '2°/-6°', rain: '20%', wear: '城市冬裝' },
      steps: [
        S('10:00', '景福宮', '10:00 有守門將換崗', N('경복궁'), ['穿韓服免門票']),
        S('13:00', '北村韓屋村', '安靜參觀', N('북촌한옥마을'), [])
      ],
      extra: ['下雨備案：國立中央博物館']
    },
    {
      id: 'd3', short: '滑雪・第 1 天', date: '1/12', dow: '二', area: '平昌', color: 'lime', hotel: 1,
      notice: [['方案', '前一晚看雪場官網，以群組通知為準']],
      wx: { sky: '晴', t: '街上 -3°/-14°', rain: '10%', slope: '-6～-10°', snow: [['雪場中段', '白天 -6～-10°', '風大']], wear: '內層＋刷毛＋雪衣，頸套拉到鼻子' },
      plans: {
        A: { title: '滑雪', steps: [S('09:00', '租雪具', '', N('용평리조트'), ['身高、鞋號先填好'], 'key'), S('10:00', '初級道練習', '滑到 16:00', '', [])] },
        B: { title: '不滑雪', steps: [S('11:00', '搭觀光纜車', '', N('발왕산 관광케이블카'), [])] }
      }
    },
    {
      id: 'd4', short: '回程', date: '1/13', dow: '三', area: '平昌 → 仁川', color: 'orange', hotel: null,
      notice: [['機場', '起飛前 3 小時到']],
      wx: { sky: '晴', t: '0°/-9°', rain: '10%', wear: '城市冬裝' },
      steps: [S('10:00', '退房', '', '', []), S('17:00', '起飛', '', N('인천국제공항 제1여객터미널'), [])]
    }
  ],

  // 有備案的日子才需要這四個；沒有就整段刪掉
  planTitle: '滑雪方案', planNote: '依雪場開放狀況選方案。',
  planInfo: { A: { name: '滑雪', when: '雪場有開' }, B: { name: '不滑雪', when: '雪場沒開或風太大' } },
  current: { d3: 'A' },     // 有 plans 的每一天，目前走哪個

  cultureTitle: '當地禮節',  // 沒有 culture 就不會顯示
  culture: [['長輩先動筷', '一起吃飯時等長輩先開始']]
};
