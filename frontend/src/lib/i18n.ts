import { SupportedLanguage } from "./types";

export const LANGUAGE_LABELS: Record<SupportedLanguage, { native: string; english: string; code: string }> = {
  en: { native: "English", english: "English", code: "EN" },
  hi: { native: "हिन्दी", english: "Hindi", code: "HI" },
  te: { native: "తెలుగు", english: "Telugu", code: "TE" },
};

type Dictionary = {
  appName: string;
  tagline: string;
  nav: {
    home: string;
    chat: string;
    schemes: string;
    legal: string;
    history: string;
    admin: string;
    settings: string;
    login: string;
    register: string;
    logout: string;
  };
  landing: {
    badge: string;
    heroTitle: string;
    heroSubtitle: string;
    startChat: string;
    browseSchemes: string;
    legalAid: string;
    feature1Title: string;
    feature1Desc: string;
    feature2Title: string;
    feature2Desc: string;
    feature3Title: string;
    feature3Desc: string;
    feature4Title: string;
    feature4Desc: string;
  };
  chat: {
    title: string;
    subtitle: string;
    placeholder: string;
    send: string;
    listening: string;
    transcribing: string;
    recordVoice: string;
    stopVoice: string;
    officialFacts: string;
    aiExplanation: string;
    sources: string;
    noEvidence: string;
    outdatedWarning: string;
    newChat: string;
    autoDetect: string;
  };
  schemes: {
    title: string;
    subtitle: string;
    searchPlaceholder: string;
    allCategories: string;
    eligibilityCheck: string;
    requiredDocs: string;
    applicationSteps: string;
    askAboutScheme: string;
    officialLink: string;
    checkNow: string;
    disclaimer: string;
  };
  legal: {
    title: string;
    subtitle: string;
    disclaimerBanner: string;
    askPlaceholder: string;
    jurisdictionLabel: string;
  };
  history: {
    title: string;
    subtitle: string;
    empty: string;
    openChat: string;
    deleteChat: string;
  };
  admin: {
    title: string;
    subtitle: string;
    uploadPdf: string;
    reprocess: string;
    deleteDoc: string;
    categories: string;
  };
  settings: {
    title: string;
    subtitle: string;
    languagePref: string;
    themePref: string;
    ttsPref: string;
    save: string;
    saved: string;
  };
};

export const I18N: Record<SupportedLanguage, Dictionary> = {
  en: {
    appName: "NyayaMitra AI",
    tagline: "Multilingual Government Scheme & Legal Aid Assistant",
    nav: {
      home: "Home",
      chat: "AI Chat Assistant",
      schemes: "Government Schemes",
      legal: "Legal Information",
      history: "Chat History",
      admin: "Admin Dashboard",
      settings: "Settings",
      login: "Sign In",
      register: "Create Account",
      logout: "Sign Out",
    },
    landing: {
      badge: "Verified Document-Grounded Civic AI • Telugu • Hindi • English",
      heroTitle: "Understand Government Schemes & Legal Rights in Your Language",
      heroSubtitle:
        "Ask questions in Telugu, Hindi, or English by text or voice. NyayaMitra AI retrieves answers strictly from uploaded official government PDFs with exact page citations and anti-hallucination guardrails.",
      startChat: "Start AI Chat",
      browseSchemes: "Explore Schemes",
      legalAid: "Legal Aid Guide",
      feature1Title: "Multilingual Voice & Text",
      feature1Desc: "Ask naturally in Telugu, Hindi, or English with Whisper speech-to-text and editable transcripts.",
      feature2Title: "Zero-Hallucination Grounding",
      feature2Desc: "Answers are strictly grounded in uploaded PDFs, separating official facts from AI explanations.",
      feature3Title: "Page-Level Source Viewer",
      feature3Desc: "Inspect cited document excerpts and jump straight to the exact PDF page reference.",
      feature4Title: "Scheme & Legal Aid Modules",
      feature4Desc: "Check preliminary scheme eligibility and access verified legal aid information safely.",
    },
    chat: {
      title: "Multilingual AI Assistant",
      subtitle: "Grounded strictly in uploaded official government and legal aid PDFs.",
      placeholder: "Ask in Telugu, Hindi, or English (e.g., రైతులకు ప్రభుత్వం అందించే పథకాల గురించి చెప్పండి)...",
      send: "Send",
      listening: "Recording audio... Tap stop when finished.",
      transcribing: "Transcribing speech with Whisper...",
      recordVoice: "Voice Input",
      stopVoice: "Stop Recording",
      officialFacts: "Official Document Facts",
      aiExplanation: "Plain-Language Explanation",
      sources: "Source Citations",
      noEvidence: "Could not be verified from the uploaded official documents.",
      outdatedWarning: "Source document may be outdated. Verify latest circular on official portals.",
      newChat: "New Conversation",
      autoDetect: "Auto-detect / Match Question",
    },
    schemes: {
      title: "Government Schemes Directory",
      subtitle: "Browse schemes extracted from official documents and run a preliminary eligibility check.",
      searchPlaceholder: "Search schemes by name, benefit, or jurisdiction...",
      allCategories: "All Categories",
      eligibilityCheck: "Preliminary Eligibility Checker",
      requiredDocs: "Required Documents",
      applicationSteps: "Application Procedure",
      askAboutScheme: "Ask AI About This Scheme",
      officialLink: "Official Portal",
      checkNow: "Evaluate Preliminary Eligibility",
      disclaimer: "Preliminary informational check only — never an official eligibility confirmation.",
    },
    legal: {
      title: "Legal Information & Aid Assistant",
      subtitle: "Documented citizen rights, legal aid services (NALSA/SLSA), and statutory procedures.",
      disclaimerBanner:
        "Important Notice: NyayaMitra AI provides general legal information strictly from uploaded documents, NOT personalized legal advice. Consult a qualified advocate or Legal Services Authority for individual cases.",
      askPlaceholder: "Ask about legal rights, free legal aid eligibility, RTI, consumer protection...",
      jurisdictionLabel: "Jurisdiction",
    },
    history: {
      title: "Conversation History",
      subtitle: "Revisit past multilingual Q&A sessions and their cited official sources.",
      empty: "No conversations yet. Start asking questions in the AI Chat Assistant.",
      openChat: "Continue Chat",
      deleteChat: "Delete",
    },
    admin: {
      title: "Admin Document Management",
      subtitle: "Upload official PDFs, monitor ingestion status, manage categories, and track versions.",
      uploadPdf: "Upload Official PDF",
      reprocess: "Reprocess",
      deleteDoc: "Delete",
      categories: "Document Categories",
    },
    settings: {
      title: "Preferences & Settings",
      subtitle: "Configure default response language, theme appearance, and optional voice playback.",
      languagePref: "Preferred Language",
      themePref: "Appearance Theme",
      ttsPref: "Optional Text-to-Speech Playback",
      save: "Save Preferences",
      saved: "Preferences saved.",
    },
  },
  hi: {
    appName: "न्यायमित्र AI",
    tagline: "बहुभाषी सरकारी योजना एवं कानूनी सहायता सहायक",
    nav: {
      home: "होम",
      chat: "AI चैट सहायक",
      schemes: "सरकारी योजनाएं",
      legal: "कानूनी जानकारी",
      history: "चैट इतिहास",
      admin: "एडमिन डैशबोर्ड",
      settings: "सेटिंग्स",
      login: "लॉग इन",
      register: "खाता बनाएं",
      logout: "लॉग आउट",
    },
    landing: {
      badge: "दस्तावेज़-आधारित विश्वसनीय AI • తెలుగు • हिन्दी • English",
      heroTitle: "अपनी भाषा में सरकारी योजनाओं और कानूनी अधिकारों को समझें",
      heroSubtitle:
        "तेलुगु, हिंदी या अंग्रेजी में लिखकर या बोलकर प्रश्न पूछें। न्यायमित्र AI केवल अपलोड किए गए आधिकारिक सरकारी PDF से सटीक पृष्ठ संदर्भों के साथ उत्तर देता है।",
      startChat: "AI चैट शुरू करें",
      browseSchemes: "योजनाएं देखें",
      legalAid: "कानूनी सहायता",
      feature1Title: "बहुभाषी वॉइस और टेक्स्ट",
      feature1Desc: "Whisper वॉइस इनपुट के साथ हिंदी, तेलुगु या अंग्रेजी में प्रश्न पूछें और सबमिट करने से पहले टेक्स्ट संपादित करें।",
      feature2Title: "भ्रम-मुक्त सटीक उत्तर",
      feature2Desc: "सभी उत्तर आधिकारिक PDF पर आधारित हैं, जिसमें आधिकारिक तथ्य और AI व्याख्या अलग दिखते हैं।",
      feature3Title: "पृष्ठ-स्तरीय PDF संदर्भ",
      feature3Desc: "संदर्भित पृष्ठ संख्या पर क्लिक करके सीधे मूल सरकारी दस्तावेज़ देखें।",
      feature4Title: "पात्रता जांच और कानूनी सहायता",
      feature4Desc: "दस्तावेज़ीकृत नियमों से प्रारंभिक योजना पात्रता जांचें और कानूनी सहायता मार्गदर्शन पाएं।",
    },
    chat: {
      title: "बहुभाषी AI सहायक",
      subtitle: "केवल अपलोड किए गए आधिकारिक सरकारी और कानूनी PDF पर आधारित।",
      placeholder: "हिंदी, तेलुगु या अंग्रेजी में पूछें...",
      send: "भेजें",
      listening: "आवाज़ रिकॉर्ड हो रही है... समाप्त होने पर रोकें दबाएं।",
      transcribing: "Whisper से आवाज़ को टेक्स्ट में बदला जा रहा है...",
      recordVoice: "वॉइस इनपुट",
      stopVoice: "रिकॉर्डिंग रोकें",
      officialFacts: "आधिकारिक दस्तावेज़ तथ्य",
      aiExplanation: "सरल भाषा में व्याख्या",
      sources: "स्रोत संदर्भ",
      noEvidence: "अपलोड किए गए आधिकारिक दस्तावेजों से इसकी पुष्टि नहीं की जा सकी।",
      outdatedWarning: "स्रोत दस्तावेज़ पुराना हो सकता है। नवीनतम आधिकारिक सूचना अवश्य जांचें।",
      newChat: "नई बातचीत",
      autoDetect: "स्वतः पहचान / प्रश्न की भाषा",
    },
    schemes: {
      title: "सरकारी योजना निर्देशिका",
      subtitle: "आधिकारिक दस्तावेजों से प्राप्त योजनाएं देखें और प्रारंभिक पात्रता जांचें।",
      searchPlaceholder: "योजना का नाम, लाभ या क्षेत्र खोजें...",
      allCategories: "सभी श्रेणियां",
      eligibilityCheck: "प्रारंभिक पात्रता जांच",
      requiredDocs: "आवश्यक दस्तावेज़",
      applicationSteps: "आवेदन प्रक्रिया",
      askAboutScheme: "इस योजना के बारे में पूछें",
      officialLink: "आधिकारिक वेबसाइट",
      checkNow: "पात्रता जांचें",
      disclaimer: "यह केवल प्रारंभिक जानकारी जांच है — आधिकारिक पात्रता पुष्टि नहीं है।",
    },
    legal: {
      title: "कानूनी जानकारी एवं सहायता सहायक",
      subtitle: "दस्तावेज़ीकृत नागरिक अधिकार, मुफ्त कानूनी सहायता (NALSA/SLSA) और कानूनी प्रक्रियाएं।",
      disclaimerBanner:
        "महत्वपूर्ण सूचना: न्यायमित्र AI अपलोड किए गए दस्तावेजों से सामान्य कानूनी जानकारी देता है, व्यक्तिगत कानूनी सलाह नहीं। किसी व्यक्तिगत मामले के लिए योग्य वकील या विधिक सेवा प्राधिकरण से संपर्क करें।",
      askPlaceholder: "कानूनी अधिकार, मुफ्त कानूनी सहायता, RTI या उपभोक्ता अधिकारों के बारे में पूछें...",
      jurisdictionLabel: "अधिकार क्षेत्र",
    },
    history: {
      title: "चैट इतिहास",
      subtitle: "पिछली बहुभाषी बातचीत और उनके आधिकारिक स्रोत दोबारा देखें।",
      empty: "अभी कोई बातचीत नहीं है। AI चैट सहायक में प्रश्न पूछकर शुरुआत करें।",
      openChat: "चैट खोलें",
      deleteChat: "हटाएं",
    },
    admin: {
      title: "एडमिन दस्तावेज़ प्रबंधन",
      subtitle: "आधिकारिक PDF अपलोड करें, प्रोसेसिंग स्थिति देखें, श्रेणियां और संस्करण प्रबंधित करें।",
      uploadPdf: "आधिकारिक PDF अपलोड करें",
      reprocess: "पुनः प्रोसेस करें",
      deleteDoc: "हटाएं",
      categories: "दस्तावेज़ श्रेणियां",
    },
    settings: {
      title: "सेटिंग्स और प्राथमिकताएं",
      subtitle: "डिफ़ॉल्ट भाषा, लाइट/डार्क थीम और वैकल्पिक वॉइस प्लेबैक सेट करें।",
      languagePref: "पसंदीदा भाषा",
      themePref: "थीम मोड",
      ttsPref: "वॉइस प्लेबैक (Text-to-Speech)",
      save: "प्राथमिकताएं सहेजें",
      saved: "प्राथमिकताएं सहेजी गईं।",
    },
  },
  te: {
    appName: "న్యాయమిత్ర AI",
    tagline: "బహుభాషా ప్రభుత్వ పథకాలు & న్యాయ సహాయక అసిస్టెంట్",
    nav: {
      home: "హోమ్",
      chat: "AI చాట్ సహాయకుడు",
      schemes: "ప్రభుత్వ పథకాలు",
      legal: "న్యాయ సమాచారం",
      history: "చాట్ చరిత్ర",
      admin: "అడ్మిన్ డ్యాష్‌బోర్డ్",
      settings: "సెట్టింగ్‌లు",
      login: "లాగిన్",
      register: "ఖాతా సృష్టించండి",
      logout: "లాగ్ అవుట్",
    },
    landing: {
      badge: "అధికారిక పత్రాల ఆధారిత AI • తెలుగు • हिन्दी • English",
      heroTitle: "మీ భాషలో ప్రభుత్వ పథకాలు & చట్టపరమైన హక్కులను తెలుసుకోండి",
      heroSubtitle:
        "తెలుగు, హిందీ లేదా ఆంగ్లంలో టైప్ చేసి లేదా వాయిస్ ద్వారా ప్రశ్నలు అడగండి. న్యాయమిత్ర AI అప్‌లోడ్ చేసిన అధికారిక ప్రభుత్వ PDF పత్రాల నుండి ఖచ్చితమైన పేజీ ఆధారాలతో సమాధానం ఇస్తుంది.",
      startChat: "AI చాట్ ప్రారంభించండి",
      browseSchemes: "పథకాలు చూడండి",
      legalAid: "న్యాయ సహాయం",
      feature1Title: "బహుభాషా వాయిస్ & టెక్స్ట్",
      feature1Desc: "Whisper స్పీచ్-టు-టెక్స్ట్ ద్వారా తెలుగు, హిందీ, ఆంగ్లంలో మాట్లాడి సవరించుకుని పంపండి.",
      feature2Title: "నిరాధార సమాచారం లేని RAG",
      feature2Desc: "ప్రభుత్వ పత్రాలలోని వాస్తవాలు మరియు AI వివరణను స్పష్టంగా వేరు చేసి చూపిస్తుంది.",
      feature3Title: "పేజీ నంబర్ ఆధారాలు & PDF వ్యూయర్",
      feature3Desc: "పేజీ నంబర్‌పై క్లిక్ చేసి అసలు అధికారిక PDF పత్రాన్ని వెంటనే చూడండి.",
      feature4Title: "అర్హత తనిఖీ & న్యాయ సహాయం",
      feature4Desc: "పత్రాల ఆధారంగా ప్రాథమిక పథక అర్హతను తనిఖీ చేయండి మరియు న్యాయ సహాయ మార్గదర్శనం పొందండి.",
    },
    chat: {
      title: "బహుభాషా AI సహాయకుడు",
      subtitle: "అప్‌లోడ్ చేసిన అధికారిక ప్రభుత్వ మరియు న్యాయ సహాయ PDF ల ఆధారంగా మాత్రమే సమాధానాలు.",
      placeholder: "తెలుగు, హిందీ లేదా ఆంగ్లంలో అడగండి (ఉదా: రైతులకు ప్రభుత్వం అందించే పథకాల గురించి చెప్పండి)...",
      send: "పంపండి",
      listening: "వాయిస్ రికార్డ్ అవుతోంది... పూర్తయ్యాక ఆపండి.",
      transcribing: "Whisper ద్వారా మాటలను టెక్స్ట్‌గా మారుస్తున్నాము...",
      recordVoice: "వాయిస్ ఇన్‌పుట్",
      stopVoice: "రికార్డింగ్ ఆపండి",
      officialFacts: "అధికారిక పత్రాల వాస్తవాలు",
      aiExplanation: "సులభమైన వివరణ",
      sources: "మూల ఆధారాలు (Citations)",
      noEvidence: "అప్‌లోడ్ చేసిన అధికారిక పత్రాలలో ఈ సమాచారం ధృవీకరించబడలేదు.",
      outdatedWarning: "మూల పత్రం పాతది కావచ్చు. దయచేసి తాజా అధికారిక ప్రకటనలను సరిచూసుకోండి.",
      newChat: "కొత్త సంభాషణ",
      autoDetect: "భాషను స్వయంచాలకంగా గుర్తించు",
    },
    schemes: {
      title: "ప్రభుత్వ పథకాల డైరెక్టరీ",
      subtitle: "అధికారిక పత్రాల నుండి సేకరించిన పథకాలను చూడండి మరియు ప్రాథమిక అర్హతను తనిఖీ చేయండి.",
      searchPlaceholder: "పథకం పేరు, ప్రయోజనం లేదా ప్రాంతం ద్వారా వెతకండి...",
      allCategories: "అన్ని వర్గాలు",
      eligibilityCheck: "ప్రాథమిక అర్హత తనిఖీ",
      requiredDocs: "అవసరమైన పత్రాలు",
      applicationSteps: "దరఖాస్తు విధానం",
      askAboutScheme: "ఈ పథకం గురించి AI ని అడగండి",
      officialLink: "అధికారిక వెబ్‌సైట్",
      checkNow: "ప్రాథమిక అర్హతను తనిఖీ చేయండి",
      disclaimer: "ఇది కేవలం ప్రాథమిక సమాచార తనిఖీ మాత్రమే — అధికారిక అర్హత నిర్ధారణ కాదు.",
    },
    legal: {
      title: "న్యాయ సమాచారం & సహాయ సహాయకుడు",
      subtitle: "చట్టపరమైన హక్కులు, ఉచిత న్యాయ సహాయ సేవలు (NALSA/SLSA) మరియు విధివిధానాలు.",
      disclaimerBanner:
        "ముఖ్య గమనిక: న్యాయమిత్ర AI అప్‌లోడ్ చేసిన పత్రాల ఆధారంగా సాధారణ న్యాయ సమాచారాన్ని మాత్రమే అందిస్తుంది, వ్యక్తిగత న్యాయ సలహా కాదు. వ్యక్తిగత కేసుల కోసం అర్హత కలిగిన న్యాయవాదిని లేదా న్యాయ సేవా అధికారిని సంప్రదించండి.",
      askPlaceholder: "పౌర హక్కులు, ఉచిత న్యాయ సహాయం, RTI లేదా వినియోగదారు హక్కుల గురించి అడగండి...",
      jurisdictionLabel: "అధికార పరిధి",
    },
    history: {
      title: "సంభాషణ చరిత్ర",
      subtitle: "పాత బహుభాషా ప్రశ్నలు మరియు వాటి అధికారిక ఆధారాలను తిరిగి చూడండి.",
      empty: "ఇంకా సంభాషణలు లేవు. AI చాట్ సహాయకుడిలో ప్రశ్న అడిగి ప్రారంభించండి.",
      openChat: "చాట్ తెరవండి",
      deleteChat: "తొలగించు",
    },
    admin: {
      title: "అడ్మిన్ పత్రాల నిర్వహణ",
      subtitle: "అధికారిక PDF లను అప్‌లోడ్ చేయండి, ప్రాసెసింగ్ స్థితిని చూడండి, వర్గాలు మరియు వెర్షన్లను నిర్వహించండి.",
      uploadPdf: "అధికారిక PDF అప్‌లోడ్ చేయండి",
      reprocess: "తిరిగి ప్రాసెస్ చేయండి",
      deleteDoc: "తొలగించు",
      categories: "పత్రాల వర్గాలు",
    },
    settings: {
      title: "సెట్టింగ్‌లు & ప్రాధాన్యతలు",
      subtitle: "డిఫాల్ట్ భాష, లైట్/డార్క్ థీమ్ మరియు ఐచ్ఛిక వాయిస్ ప్లేబ్యాక్‌ను ఎంచుకోండి.",
      languagePref: "ఇష్టపడే భాష",
      themePref: "థీమ్ మోడ్",
      ttsPref: "ఐచ్ఛిక టెక్స్ట్-టు-స్పీచ్ ప్లేబ్యాక్",
      save: "సెట్టింగ్‌లు సేవ్ చేయండి",
      saved: "సెట్టింగ్‌లు సేవ్ చేయబడ్డాయి.",
    },
  },
};
