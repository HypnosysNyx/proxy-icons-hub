// proxy-icons-hub · Mihomo / Clash Verge Rev / FlClash 全局覆写脚本
// 生成时间：2026-12-21T10:08:25Z（由 scripts/build.py 动态生成，请勿手改）
//
// 用法：
//   - Clash Verge Rev：订阅右键 -> 编辑覆写脚本（或全局扩展脚本），粘贴本文件全部内容。
//   - FlClash：配置 -> 覆写脚本中粘贴本文件全部内容。
//   - Mihomo Party / 其他支持 function main(config) 覆写的客户端同理。
//
// 行为：按策略组名称中的中英文关键词（地区 / 流媒体 / AI / 游戏 / 广告拦截 /
// 直连 / 漏网之鱼等）为 config["proxy-groups"] 中每个命中的策略组设置 icon
// （覆盖已有 icon；未命中的策略组保持原样）。图标 URL 来自上游图标库的
// jsDelivr CDN 直链。规则按顺序首个命中生效，地区规则优先于服务规则。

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
  },
  {
    "key": "auto",
    "label": "自动选择",
    "pattern": "(自动选择|自動選擇|自动|自動|延迟选优|延遲選優|Auto|URL[-\\s]?Test|UrlTest|Best\\s*Latency)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Auto.png"
  },
  {
    "key": "fallback-group",
    "label": "故障转移",
    "pattern": "(故障转移|故障轉移|故障切换|故障切換|容灾|容災|Fallback|Failover|Fail[-\\s]?Over)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Available.png"
  },
  {
    "key": "load-balance",
    "label": "负载均衡",
    "pattern": "(负载均衡|負載均衡|均衡|Load[-\\s]?Balance|Round[-\\s]?Robin|Balancing)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Round_Robin.png"
  },
  {
    "key": "netflix",
    "label": "Netflix",
    "pattern": "(Netflix|奈飞|奈飛)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Netflix.png"
  },
  {
    "key": "youtube",
    "label": "YouTube",
    "pattern": "(YouTube|油管)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/YouTube.png"
  },
  {
    "key": "disney-plus",
    "label": "Disney+",
    "pattern": "(Disney\\+?|迪士尼)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Disney.png"
  },
  {
    "key": "spotify",
    "label": "Spotify",
    "pattern": "(Spotify|声破天|聲破天)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Spotify.png"
  },
  {
    "key": "tiktok",
    "label": "TikTok",
    "pattern": "(TikTok|抖音国际|抖音國際)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/TikTok.png"
  },
  {
    "key": "bilibili",
    "label": "Bilibili",
    "pattern": "(Bilibili|哔哩哔哩|嗶哩嗶哩|B站|B\\s*站)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/bilibili.png"
  },
  {
    "key": "emby",
    "label": "Emby",
    "pattern": "(Emby|媒体库|媒體庫|影视|影視)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Emby.png"
  },
  {
    "key": "streaming",
    "label": "流媒体",
    "pattern": "(流媒体|流媒體|国际媒体|國際媒體|海外媒体|海外媒體|Streaming|Foreign\\s*Media)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Streaming.png"
  },
  {
    "key": "ai",
    "label": "AI 服务",
    "pattern": "(OpenAI|ChatGPT|Claude|Gemini|Copilot|人工智能|AI\\s*服务|AI\\s*服務|\\bAI\\b)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/AI.png"
  },
  {
    "key": "telegram",
    "label": "Telegram",
    "pattern": "(Telegram|电报|電報|纸飞机|紙飛機)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Telegram.png"
  },
  {
    "key": "apple",
    "label": "Apple",
    "pattern": "(Apple|苹果|蘋果|iCloud|App\\s*Store)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Apple.png"
  },
  {
    "key": "google",
    "label": "Google",
    "pattern": "(Google|谷歌|Gmail|YouTube\\s*Music)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Gmail.png"
  },
  {
    "key": "microsoft",
    "label": "Microsoft",
    "pattern": "(Microsoft|微软|微軟|OneDrive|Office\\s*365|Outlook)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/OneDrive.png"
  },
  {
    "key": "github",
    "label": "GitHub",
    "pattern": "(GitHub|GitLab|代码托管|代碼託管)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/GitHub.png"
  },
  {
    "key": "game",
    "label": "游戏",
    "pattern": "(游戏|遊戲|Game|Gaming|Steam|PlayStation|Xbox|Nintendo|Epic\\s*Games)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Game.png"
  },
  {
    "key": "ads",
    "label": "广告拦截",
    "pattern": "(广告拦截|廣告攔截|广告|廣告|去广告|去廣告|AdBlock|Ad[-\\s]?Block|Advertising|Reject|拦截|攔截)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Reject.png"
  },
  {
    "key": "global",
    "label": "全球 / 节点选择",
    "pattern": "(节点选择|節點選擇|手动选择|手動選擇|全球|国际|國際|代理|Proxy|Select|Global|GLOBAL|出国|出國)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Proxy.png"
  },
  {
    "key": "direct",
    "label": "直连",
    "pattern": "(直连|直連|直接连接|直接連接|国内|國內|大陆|大陸|Direct|Domestic|Bypass|China\\s*Direct)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Bypass.png"
  },
  {
    "key": "final",
    "label": "漏网之鱼",
    "pattern": "(漏网之鱼|漏網之魚|兜底|其他|其它|Final|Others?|MATCH|Unknown|未分类|未分類)",
    "icon": "https://cdn.jsdelivr.net/gh/Koolson/Qure@master/IconSet/Color/Final.png"
  }
];

function main(config) {
  if (!config || typeof config !== "object") {
    return config;
  }
  const groups = config["proxy-groups"];
  if (!Array.isArray(groups)) {
    return config;
  }
  const compiled = ICON_RULES.map(function (rule) {
    return { label: rule.label, icon: rule.icon, regex: new RegExp(rule.pattern, "i") };
  });
  groups.forEach(function (group) {
    if (!group || typeof group.name !== "string") {
      return;
    }
    for (let i = 0; i < compiled.length; i++) {
      if (compiled[i].regex.test(group.name)) {
        group.icon = compiled[i].icon;
        break;
      }
    }
  });
  return config;
}
