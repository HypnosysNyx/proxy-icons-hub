// proxy-icons-hub · Sub-Store 脚本操作符
// 生成时间：2026-12-21T10:08:25Z（由 scripts/build.py 动态生成，请勿手改）
//
// 用法：在 Sub-Store 的订阅 / 组合订阅中添加「脚本操作」操作符，
// 粘贴本文件全部内容（或填入本文件在你仓库中的 Raw / jsDelivr 链接）。
//
// 行为：按节点名称中的地区关键词（中英文：香港 / 台湾 / 新加坡 / 日本 /
// 美国 / 韩国 / 英国 / 德国 / 法国 / 俄罗斯 / 澳大利亚 / 加拿大 / 印度 /
// 土耳其 / 阿联酋等）为节点补齐 icon 字段；默认保留节点已有 icon，
// 传入参数 overwrite=true（$arguments.overwrite）时强制覆盖已有 icon。
// 未命中任何地区规则的节点保持原样。图标 URL 为上游图标库的 jsDelivr 直链。

const ICON_RULES = [
  {
    "key": "hong-kong",
    "label": "香港",
    "pattern": "(香港|港澳|Hong\\s*Kong|\\bHK\\b|HKG)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/HK.png"
  },
  {
    "key": "macao",
    "label": "澳门",
    "pattern": "(澳门|澳門|Macao|Macau|\\bMO\\b)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/MO.png"
  },
  {
    "key": "taiwan",
    "label": "台湾",
    "pattern": "(台湾|台灣|台北|Taiwan|Taipei|\\bTW\\b|TPE)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/TW.png"
  },
  {
    "key": "singapore",
    "label": "新加坡",
    "pattern": "(新加坡|狮城|獅城|Singapore|\\bSG\\b|\\bSIN\\b)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/SG.png"
  },
  {
    "key": "japan",
    "label": "日本",
    "pattern": "(日本|东京|東京|大阪|Japan|Tokyo|Osaka|\\bJP\\b|NRT|HND|KIX)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/JP.png"
  },
  {
    "key": "korea",
    "label": "韩国",
    "pattern": "(韩国|韓國|首尔|首爾|Korea|Seoul|\\bKR\\b|ICN)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/KR.png"
  },
  {
    "key": "united-states",
    "label": "美国",
    "pattern": "(美国|美國|洛杉矶|洛杉磯|纽约|紐約|西雅图|西雅圖|硅谷|矽谷|圣何塞|聖何塞|旧金山|舊金山|芝加哥|达拉斯|達拉斯|United\\s*States|America|USA|\\bUS\\b|Los\\s*Angeles|New\\s*York|Seattle|San\\s*Jose|San\\s*Francisco|LAX|SFO|SJC|JFK|ORD|DFW)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/US.png"
  },
  {
    "key": "united-kingdom",
    "label": "英国",
    "pattern": "(英国|英國|伦敦|倫敦|United\\s*Kingdom|Britain|London|\\bUK\\b|\\bGB\\b|LHR)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/UK.png"
  },
  {
    "key": "germany",
    "label": "德国",
    "pattern": "(德国|德國|法兰克福|法蘭克福|柏林|Germany|Frankfurt|Berlin|\\bDE\\b|FRA)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/DE.png"
  },
  {
    "key": "france",
    "label": "法国",
    "pattern": "(法国|法國|巴黎|France|Paris|\\bFR\\b|CDG)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/FR.png"
  },
  {
    "key": "russia",
    "label": "俄罗斯",
    "pattern": "(俄罗斯|俄羅斯|莫斯科|Russia|Moscow|\\bRU\\b)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/RU.png"
  },
  {
    "key": "australia",
    "label": "澳大利亚",
    "pattern": "(澳大利亚|澳大利亞|澳洲|悉尼|墨尔本|墨爾本|Australia|Sydney|Melbourne|\\bAU\\b|SYD)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/AU.png"
  },
  {
    "key": "canada",
    "label": "加拿大",
    "pattern": "(加拿大|多伦多|多倫多|温哥华|溫哥華|Canada|Toronto|Vancouver|\\bCA\\b|YYZ|YVR)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/CA.png"
  },
  {
    "key": "india",
    "label": "印度",
    "pattern": "(印度|孟买|孟買|India|Mumbai|\\bIN\\b|BOM)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/IN.png"
  },
  {
    "key": "turkey",
    "label": "土耳其",
    "pattern": "(土耳其|伊斯坦布尔|伊斯坦堡|Turkey|Türkiye|Turkiye|Istanbul|\\bTR\\b|IST)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/TR.png"
  },
  {
    "key": "uae",
    "label": "阿联酋",
    "pattern": "(阿联酋|阿聯酋|迪拜|United\\s*Arab\\s*Emirates|UAE|Dubai|\\bAE\\b|DXB)",
    "icon": "https://cdn.jsdelivr.net/gh/Orz-3/mini@master/Alpha/AE.png"
  },
  {
    "key": "china",
    "label": "中国大陆",
    "pattern": "(中国大陆|中國大陸|回国|回國|China\\s*Mainland|\\bCN\\b)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/CN.png"
  }
];

function operator(proxies, targetPlatform, context) {
  if (!Array.isArray(proxies)) {
    return proxies;
  }
  const args = typeof $arguments !== "undefined" && $arguments ? $arguments : {};
  const overwrite =
    args.overwrite === true || args.overwrite === "true" || args.overwrite === 1;
  const compiled = ICON_RULES.map(function (rule) {
    return { label: rule.label, icon: rule.icon, regex: new RegExp(rule.pattern, "i") };
  });
  proxies.forEach(function (proxy) {
    if (!proxy || typeof proxy.name !== "string") {
      return;
    }
    if (proxy.icon && !overwrite) {
      return;
    }
    for (let i = 0; i < compiled.length; i++) {
      if (compiled[i].regex.test(proxy.name)) {
        proxy.icon = compiled[i].icon;
        break;
      }
    }
  });
  return proxies;
}
