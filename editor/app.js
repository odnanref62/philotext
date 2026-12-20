import cytoscape from "cytoscape";
import { Schema } from "prosemirror-model";
import { EditorState, Plugin } from "prosemirror-state";
import { EditorView, Decoration, DecorationSet } from "prosemirror-view";

(function () {
  "use strict";

  var TEXTO_INICIAL = "En un lugar de la Mancha, de cuyo nombre no quiero acordarme.";

  /* ================= i18n (es / it / en) ================= */

  var I18N = {
    es: {
      title: "philotext — editor con asistente DeepSeek",
      resumir: "Resumir",
      variantes: "Normalizar variantes",
      aparato: "Aparato crítico",
      prompt_resumir: "Resume el documento actual de forma concisa y estructurada.",
      prompt_variantes: "Identifica en el análisis adjunto las variantes gráficas y formas arcaicas. Devuelve el bloque JSON de marcas con tipo 'variante' y, en la nota, la forma moderna propuesta.",
      prompt_aparato: "Genera un aparato crítico para este texto: enumera variantes, lecturas dudosas y lugares de interés textual, con su justificación.",
      exportar_html: "Exportar HTML",
      texto_idioma: "Idioma del texto",
      analizar: "Analizar",
      ver_tei: "Ver TEI",
      abrir: "Abrir",
      guardar_tei: "Guardar TEI",
      guardar_txt: "Guardar TXT",
      mapa: "Mapa conceptual",
      nota_offset: "Las anotaciones se alinean por offset de caracteres (se recomienda un único párrafo).",
      chat_titulo: "Asistente DeepSeek",
      explicar: "Explicar selección",
      etimologia: "Etimología de la selección",
      revisar: "Revisar análisis",
      entrada_placeholder: "Pregunta sobre el texto…",
      enviar: "Enviar",
      modal_titulo: "Mapa conceptual (coocurrencias)",
      modal_info: "Pulsa un nodo para ver su detalle.",
      sel_fragmento: "Selecciona antes un fragmento del texto.",
      sel_palabra: "Selecciona antes una palabra.",
      marcas_hechas: "✔ Marcados {n} caso(s) en el editor.",
      prompt_explicar: "Explica este fragmento del documento: «{sel}»",
      prompt_etimologia: "Dame la etimología de «{sel}» y, si procede, su lema y categoría.",
      prompt_revisar: "Revisa el análisis morfosintáctico adjunto. Señala los casos dudosos o probablemente erróneos y devuelve el bloque JSON de marcas.",
      frecuencia: "frecuencia",
      grado: "grado",
    },
    it: {
      title: "philotext — editor con assistente DeepSeek",
      resumir: "Riassumi",
      variantes: "Normalizza varianti",
      aparato: "Apparato critico",
      prompt_resumir: "Riassumi il documento attuale in modo conciso e strutturato.",
      prompt_variantes: "Individua nell'analisi allegata le varianti grafiche e le forme arcaiche. Restituisci il blocco JSON di marche con tipo 'variante' e, nella nota, la forma moderna proposta.",
      prompt_aparato: "Genera un apparato critico per questo testo: elenca varianti, lezioni dubbie e luoghi di interesse testuale, con la loro giustificazione.",
      exportar_html: "Esporta HTML",
      texto_idioma: "Lingua del testo",
      analizar: "Analizza",
      ver_tei: "Vedi TEI",
      abrir: "Apri",
      guardar_tei: "Salva TEI",
      guardar_txt: "Salva TXT",
      mapa: "Mappa concettuale",
      nota_offset: "Le annotazioni si allineano per offset di caratteri (si consiglia un solo paragrafo).",
      chat_titulo: "Assistente DeepSeek",
      explicar: "Spiega selezione",
      etimologia: "Etimologia della selezione",
      revisar: "Rivedi analisi",
      entrada_placeholder: "Chiedi sul testo…",
      enviar: "Invia",
      modal_titulo: "Mappa concettuale (co-occorrenze)",
      modal_info: "Tocca un nodo per vederne il dettaglio.",
      sel_fragmento: "Seleziona prima un frammento del testo.",
      sel_palabra: "Seleziona prima una parola.",
      marcas_hechas: "✔ Marcati {n} caso/i nell'editor.",
      prompt_explicar: "Spiega questo frammento del documento: «{sel}»",
      prompt_etimologia: "Dammi l'etimologia di «{sel}» e, se pertinente, il lemma e la categoria.",
      prompt_revisar: "Rivedi l'analisi morfosintattica allegata. Segnala i casi dubbi o probabilmente errati e restituisci il blocco JSON di marche.",
      frecuencia: "frequenza",
      grado: "grado",
    },
    en: {
      title: "philotext — editor with DeepSeek assistant",
      resumir: "Summarize",
      variantes: "Normalize variants",
      aparato: "Critical apparatus",
      prompt_resumir: "Summarize the current document concisely and in a structured way.",
      prompt_variantes: "Identify in the attached analysis the spelling variants and archaic forms. Return the JSON block of marks with type 'variante' and, in the note, the proposed modern form.",
      prompt_aparato: "Generate a critical apparatus for this text: list variants, doubtful readings, and places of textual interest, with justification.",
      exportar_html: "Export HTML",
      texto_idioma: "Text language",
      analizar: "Analyze",
      ver_tei: "View TEI",
      abrir: "Open",
      guardar_tei: "Save TEI",
      guardar_txt: "Save TXT",
      mapa: "Concept map",
      nota_offset: "Annotations align by character offset (single paragraph recommended).",
      chat_titulo: "DeepSeek assistant",
      explicar: "Explain selection",
      etimologia: "Etymology of selection",
      revisar: "Review analysis",
      entrada_placeholder: "Ask about the text…",
      enviar: "Send",
      modal_titulo: "Concept map (co-occurrences)",
      modal_info: "Tap a node to see its details.",
      sel_fragmento: "Select a passage first.",
      sel_palabra: "Select a word first.",
      marcas_hechas: "✔ {n} case(s) marked in the editor.",
      prompt_explicar: "Explain this passage of the document: «{sel}»",
      prompt_etimologia: "Give me the etymology of «{sel}» and, if applicable, its lemma and category.",
      prompt_revisar: "Review the attached morphological analysis. Flag the dubious or likely wrong cases and return the JSON block of marks.",
      frecuencia: "frequency",
      grado: "degree",
    },
    fr: {
      title: "philotext — éditeur avec assistant DeepSeek",
      resumir: "Résumer",
      variantes: "Normaliser les variantes",
      aparato: "Apparat critique",
      prompt_resumir: "Résume le document actuel de façon concise et structurée.",
      prompt_variantes: "Identifie dans l'analyse ci-jointe les variantes graphiques et les formes archaïques. Renvoie le bloc JSON de marques avec le type 'variante' et, dans la note, la forme moderne proposée.",
      prompt_aparato: "Génère un apparat critique pour ce texte : énumère les variantes, les leçons douteuses et les lieux d'intérêt textuel, avec leur justification.",
      exportar_html: "Exporter HTML",
      texto_idioma: "Langue du texte",
      analizar: "Analyser",
      ver_tei: "Voir TEI",
      abrir: "Ouvrir",
      guardar_tei: "Enregistrer TEI",
      guardar_txt: "Enregistrer TXT",
      mapa: "Carte conceptuelle",
      nota_offset: "Les annotations s'alignent par décalage de caractères (un seul paragraphe recommandé).",
      chat_titulo: "Assistant DeepSeek",
      explicar: "Expliquer la sélection",
      etimologia: "Étymologie de la sélection",
      revisar: "Réviser l'analyse",
      entrada_placeholder: "Posez une question sur le texte…",
      enviar: "Envoyer",
      modal_titulo: "Carte conceptuelle (cooccurrences)",
      modal_info: "Cliquez sur un nœud pour voir son détail.",
      sel_fragmento: "Sélectionnez d'abord un passage du texte.",
      sel_palabra: "Sélectionnez d'abord un mot.",
      marcas_hechas: "✔ {n} cas marqué(s) dans l'éditeur.",
      prompt_explicar: "Explique ce passage du document : «{sel}»",
      prompt_etimologia: "Donne-moi l'étymologie de «{sel}» et, le cas échéant, son lemme et sa catégorie.",
      prompt_revisar: "Révise l'analyse morphosyntaxique ci-jointe. Signale les cas douteux ou probablement erronés et renvoie le bloc JSON de marques.",
      frecuencia: "fréquence",
      grado: "degré",
    },
    de: {
      title: "philotext — Editor mit DeepSeek-Assistent",
      resumir: "Zusammenfassen",
      variantes: "Varianten normalisieren",
      aparato: "Kritischer Apparat",
      prompt_resumir: "Fasse das aktuelle Dokument knapp und strukturiert zusammen.",
      prompt_variantes: "Ermittle in der beigefügten Analyse die Schreibvarianten und archaischen Formen. Gib den JSON-Block mit Markierungen zurück (Typ 'variante', in der Notiz die vorgeschlagene moderne Form).",
      prompt_aparato: "Erstelle einen kritischen Apparat für diesen Text: führe Varianten, zweifelhafte Lesarten und textkritisch interessante Stellen mit Begründung auf.",
      exportar_html: "HTML exportieren",
      texto_idioma: "Sprache des Textes",
      analizar: "Analysieren",
      ver_tei: "TEI anzeigen",
      abrir: "Öffnen",
      guardar_tei: "TEI speichern",
      guardar_txt: "TXT speichern",
      mapa: "Konzeptkarte",
      nota_offset: "Anmerkungen richten sich nach Zeichenoffset (ein Absatz empfohlen).",
      chat_titulo: "DeepSeek-Assistent",
      explicar: "Auswahl erklären",
      etimologia: "Etymologie der Auswahl",
      revisar: "Analyse prüfen",
      entrada_placeholder: "Fragen Sie zum Text…",
      enviar: "Senden",
      modal_titulo: "Konzeptkarte (Kookkurrenzen)",
      modal_info: "Klicken Sie auf einen Knoten für Details.",
      sel_fragmento: "Wählen Sie zuerst einen Textabschnitt aus.",
      sel_palabra: "Wählen Sie zuerst ein Wort aus.",
      marcas_hechas: "✔ {n} Fall/Fälle im Editor markiert.",
      prompt_explicar: "Erkläre diesen Abschnitt des Dokuments: «{sel}»",
      prompt_etimologia: "Gib mir die Etymologie von «{sel}» und ggf. das Lemma und die Kategorie.",
      prompt_revisar: "Prüfe die beigefügte morphosyntaktische Analyse. Markiere zweifelhafte oder wahrscheinlich falsche Fälle und gib den JSON-Block mit Markierungen zurück.",
      frecuencia: "Häufigkeit",
      grado: "Grad",
    },
    pt: {
      title: "philotext — editor com assistente DeepSeek",
      resumir: "Resumir",
      variantes: "Normalizar variantes",
      aparato: "Aparato crítico",
      prompt_resumir: "Resume o documento atual de forma concisa e estruturada.",
      prompt_variantes: "Identifica na análise anexa as variantes gráficas e as formas arcaicas. Devolve o bloco JSON de marcas com tipo 'variante' e, na nota, a forma moderna proposta.",
      prompt_aparato: "Gera um aparato crítico para este texto: enumera variantes, lições duvidosas e lugares de interesse textual, com a sua justificação.",
      exportar_html: "Exportar HTML",
      texto_idioma: "Idioma do texto",
      analizar: "Analisar",
      ver_tei: "Ver TEI",
      abrir: "Abrir",
      guardar_tei: "Guardar TEI",
      guardar_txt: "Guardar TXT",
      mapa: "Mapa conceptual",
      nota_offset: "As anotações alinham-se por deslocamento de caracteres (recomenda-se um único parágrafo).",
      chat_titulo: "Assistente DeepSeek",
      explicar: "Explicar seleção",
      etimologia: "Etimologia da seleção",
      revisar: "Rever análise",
      entrada_placeholder: "Pergunte sobre o texto…",
      enviar: "Enviar",
      modal_titulo: "Mapa conceptual (coocorrências)",
      modal_info: "Clique num nó para ver o detalhe.",
      sel_fragmento: "Selecione primeiro um trecho do texto.",
      sel_palabra: "Selecione primeiro uma palavra.",
      marcas_hechas: "✔ {n} caso(s) marcado(s) no editor.",
      prompt_explicar: "Explica este trecho do documento: «{sel}»",
      prompt_etimologia: "Dá-me a etimologia de «{sel}» e, se aplicável, o seu lema e categoria.",
      prompt_revisar: "Rever a análise morfossintática anexa. Assinala os casos duvidosos ou provavelmente errados e devolve o bloco JSON de marcas.",
      frecuencia: "frequência",
      grado: "grau",
    },
    pl: {
      title: "philotext — edytor z asystentem DeepSeek",
      resumir: "Streszczaj",
      variantes: "Normalizuj warianty",
      aparato: "Aparat krytyczny",
      prompt_resumir: "Streszczaj bieżący dokument zwięźle i w uporządkowany sposób.",
      prompt_variantes: "Wskaż w załączonej analizie warianty graficzne i formy archaiczne. Zwróć blok JSON z oznaczeniami (typ 'variante', w notatce proponowana forma współczesna).",
      prompt_aparato: "Wygeneruj aparat krytyczny dla tego tekstu: wymień warianty, wątpliwe lekcje i miejsca interesujące tekstologicznie, wraz z uzasadnieniem.",
      exportar_html: "Eksportuj HTML",
      texto_idioma: "Język tekstu",
      analizar: "Analizuj",
      ver_tei: "Pokaż TEI",
      abrir: "Otwórz",
      guardar_tei: "Zapisz TEI",
      guardar_txt: "Zapisz TXT",
      mapa: "Mapa pojęć",
      nota_offset: "Adnotacje są wyrównane według przesunięcia znaków (zalecany jeden akapit).",
      chat_titulo: "Asystent DeepSeek",
      explicar: "Wyjaśnij zaznaczenie",
      etimologia: "Etymologia zaznaczenia",
      revisar: "Przejrzyj analizę",
      entrada_placeholder: "Zapytaj o tekst…",
      enviar: "Wyślij",
      modal_titulo: "Mapa pojęć (współwystępowania)",
      modal_info: "Kliknij węzeł, aby zobaczyć szczegóły.",
      sel_fragmento: "Najpierw zaznacz fragment tekstu.",
      sel_palabra: "Najpierw zaznacz słowo.",
      marcas_hechas: "✔ Zaznaczono {n} przypadków w edytorze.",
      prompt_explicar: "Wyjaśnij ten fragment dokumentu: «{sel}»",
      prompt_etimologia: "Podaj etymologię słowa «{sel}» oraz, jeśli to stosowne, jego lemat i kategorię.",
      prompt_revisar: "Przejrzyj załączoną analizę morfosyntaktyczną. Wskaż przypadki wątpliwe lub prawdopodobnie błędne i zwróć blok JSON z oznaczeniami.",
      frecuencia: "częstotliwość",
      grado: "stopień",
    },
    ru: {
      title: "philotext — редактор с ассистентом DeepSeek",
      resumir: "Резюме",
      variantes: "Нормализовать варианты",
      aparato: "Критический аппарат",
      prompt_resumir: "Кратко и структурированно резюмируй текущий документ.",
      prompt_variantes: "Определи в приложенном анализе графические варианты и архаичные формы. Верни блок JSON с пометками (тип 'variante', в примечании — предлагаемая современная форма).",
      prompt_aparato: "Составь критический аппарат для этого текста: перечисли варианты, сомнительные чтения и текстологически значимые места с обоснованием.",
      exportar_html: "Экспорт HTML",
      texto_idioma: "Язык текста",
      analizar: "Анализировать",
      ver_tei: "Показать TEI",
      abrir: "Открыть",
      guardar_tei: "Сохранить TEI",
      guardar_txt: "Сохранить TXT",
      mapa: "Карта понятий",
      nota_offset: "Аннотации выравниваются по смещению символов (рекомендуется один абзац).",
      chat_titulo: "Ассистент DeepSeek",
      explicar: "Объяснить выделение",
      etimologia: "Этимология выделения",
      revisar: "Проверить анализ",
      entrada_placeholder: "Спросите о тексте…",
      enviar: "Отправить",
      modal_titulo: "Карта понятий (совместная встречаемость)",
      modal_info: "Нажмите на узел, чтобы увидеть детали.",
      sel_fragmento: "Сначала выделите фрагмент текста.",
      sel_palabra: "Сначала выделите слово.",
      marcas_hechas: "✔ Отмечено {n} случаев в редакторе.",
      prompt_explicar: "Объясни этот фрагмент документа: «{sel}»",
      prompt_etimologia: "Дай этимологию слова «{sel}» и, если уместно, его лемму и категорию.",
      prompt_revisar: "Проверь приложенный морфосинтаксический анализ. Отметь сомнительные или вероятно ошибочные случаи и верни блок JSON с пометками.",
      frecuencia: "частота",
      grado: "степень",
    },
  };

  var uiLang = "es";

  function t(clave, vars) {
    var s = (I18N[uiLang] && I18N[uiLang][clave]) || I18N.es[clave] || clave;
    if (vars) {
      Object.keys(vars).forEach(function (k) {
        s = s.replace("{" + k + "}", vars[k]);
      });
    }
    return s;
  }

  function aplicarIdioma() {
    document.querySelectorAll("[data-i18n]").forEach(function (el) {
      el.textContent = t(el.getAttribute("data-i18n"));
    });
    document.querySelectorAll("[data-i18n-ph]").forEach(function (el) {
      el.setAttribute("placeholder", t(el.getAttribute("data-i18n-ph")));
    });
    document.title = t("title");
  }

  /* ================= Editor (ProseMirror) ================= */

  var schema = new Schema({
    nodes: {
      doc: { content: "paragraph+" },
      paragraph: {
        content: "text*",
        toDOM: function () { return ["p", 0]; },
        parseDOM: [{ tag: "p" }],
      },
      text: {},
    },
  });

  var view = null;
  var analisisActual = null;
  var marcasResueltas = null;
  var timer = null;

  function postJSON(url, body) {
    return fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  }

  var pluginDecoraciones = new Plugin({
    state: {
      init: function () { return DecorationSet.empty; },
      apply: function (tr, set) {
        var meta = tr.getMeta(pluginDecoraciones);
        if (meta) return meta;
        return set.map(tr.mapping, tr.doc);
      },
    },
    props: {
      decorations: function (state) { return pluginDecoraciones.getState(state); },
    },
  });

  function construirDecoraciones(doc, analisis, marcas) {
    // Los offsets vienen en el texto plano (con "\n"); ProSeMirror añade 1
    // posición por la apertura del párrafo inicial y 1 más por cada salto.
    var flat = doc.textBetween(0, doc.content.size, "\n");
    function posFlat(offset) {
      var breaks = 0;
      for (var i = 0; i < offset && i < flat.length; i++) {
        if (flat.charCodeAt(i) === 10) breaks++;
      }
      return offset + 1 + breaks;
    }
    var decos = [];
    if (analisis) {
      analisis.tokens.forEach(function (t) {
        if (t.is_punct) return;
        var clase = "pos-" + (t.pos || "X") + (t.corregido ? " corregido" : "");
        var titulo = t.text + " — lema: " + t.lemma + " · POS: " + t.pos +
          (t.morph ? " · " + t.morph : "") +
          (t.corregido ? " · ✓ corregido" + (t.nota ? ": " + t.nota : "") : "");
        decos.push(Decoration.inline(posFlat(t.idx), posFlat(t.end), {
          class: clase,
          title: titulo,
        }));
      });
    }
    if (marcas) {
      marcas.forEach(function (m) {
        decos.push(Decoration.inline(posFlat(m.from), posFlat(m.to), {
          class: "marca-ia",
          title: m.titulo,
        }));
      });
    }
    return DecorationSet.create(doc, decos);
  }

  function aplicarDecoraciones() {
    if (!view) return;
    var set = construirDecoraciones(view.state.doc, analisisActual, marcasResueltas);
    view.dispatch(view.state.tr.setMeta(pluginDecoraciones, set));
  }

  function docDesde(texto) {
    var parrafos = texto.split("\n").map(function (p) {
      return schema.node("paragraph", null, schema.text(p));
    });
    return schema.node("doc", null, parrafos);
  }

  function inicializar(texto) {
    var state = EditorState.create({ doc: docDesde(texto), plugins: [pluginDecoraciones] });
    if (view) view.destroy();
    view = new EditorView(document.querySelector("#editor"), { state: state });
    view.dom.addEventListener("input", programarAnalisis);
  }

  function textoActual() {
    return view ? view.state.doc.textBetween(0, view.state.doc.content.size, "\n") : "";
  }

  function langActual() {
    return document.querySelector("#lang").value;
  }

  function analizar() {
    var texto = textoActual();
    var lang = langActual();
    postJSON("/api/analizar", { texto: texto, lang: lang })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        if (textoActual() !== texto) return;
        analisisActual = data;
        marcasResueltas = null;
        aplicarDecoraciones();
      })
      .catch(function (e) { console.error(e); });
  }

  function programarAnalisis() {
    clearTimeout(timer);
    timer = setTimeout(analizar, 700);
  }

  function verTei() {
    var texto = textoActual();
    var lang = langActual();
    postJSON("/api/tei", { texto: texto, lang: lang })
      .then(function (r) { return r.text(); })
      .then(function (xml) {
        var pre = document.querySelector("#tei");
        pre.textContent = xml;
        pre.style.display = "block";
      })
      .catch(function (e) { console.error(e); });
  }

  document.querySelector("#analizar").addEventListener("click", analizar);
  document.querySelector("#ver-tei").addEventListener("click", verTei);

  /* ================= Persistencia (abrir / guardar) ================= */

  function descargar(nombre, contenido, tipo) {
    var blob = new Blob([contenido], { type: tipo || "text/plain;charset=utf-8" });
    var url = URL.createObjectURL(blob);
    var a = document.createElement("a");
    a.href = url;
    a.download = nombre;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  function guardarTei() {
    var texto = textoActual();
    var lang = langActual();
    postJSON("/api/tei", { texto: texto, lang: lang })
      .then(function (r) { return r.text(); })
      .then(function (xml) {
        descargar("documento.tei", xml, "application/xml;charset=utf-8");
      })
      .catch(function (e) { console.error(e); });
  }

  function guardarTxt() {
    descargar("documento.txt", textoActual(), "text/plain;charset=utf-8");
  }

  function exportarHtml() {
    var texto = textoActual();
    var lang = langActual();
    postJSON("/api/exportar", { texto: texto, lang: lang })
      .then(function (r) { return r.text(); })
      .then(function (html) {
        descargar("documento_anotado.html", html, "text/html;charset=utf-8");
      })
      .catch(function (e) { console.error(e); });
  }

  function extraerTextoDeTei(xml) {
    try {
      var doc = new DOMParser().parseFromString(xml, "text/xml");
      var body = doc.querySelector("body");
      if (body) return body.textContent.trim();
    } catch (e) { /* fallback */ }
    return xml.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ").trim();
  }

  function abrirArchivo(file) {
    var nombre = (file.name || "").toLowerCase();
    var lector = new FileReader();
    lector.onload = function () {
      var contenido = String(lector.result);
      var texto = (nombre.endsWith(".tei") || nombre.endsWith(".xml"))
        ? extraerTextoDeTei(contenido)
        : contenido;
      marcasResueltas = null;
      analisisActual = null;
      inicializar(texto);
      analizar();
    };
    lector.readAsText(file);
  }

  document.querySelector("#guardar-tei").addEventListener("click", guardarTei);
  document.querySelector("#guardar-txt").addEventListener("click", guardarTxt);
  document.querySelector("#exportar-html").addEventListener("click", exportarHtml);
  document.querySelector("#abrir").addEventListener("click", function () {
    document.querySelector("#archivo").click();
  });
  document.querySelector("#archivo").addEventListener("change", function (e) {
    if (e.target.files && e.target.files[0]) abrirArchivo(e.target.files[0]);
    e.target.value = "";
  });

  /* ================= Asistente IA ================= */

  var historial = [];
  var mensajesEl = document.querySelector("#mensajes");
  var entradaEl = document.querySelector("#entrada");

  function crearBurbuja(rol) {
    var el = document.createElement("div");
    el.className = "msg " + rol;
    mensajesEl.appendChild(el);
    mensajesEl.scrollTop = mensajesEl.scrollHeight;
    return el;
  }

  function enviar(mensaje, opciones) {
    opciones = opciones || {};
    mensaje = (mensaje || "").trim();
    if (!mensaje) return;

    var burbujaUser = crearBurbuja("user");
    burbujaUser.textContent = mensaje;
    historial.push({ rol: "user", contenido: mensaje });

    var burbujaAsistente = crearBurbuja("assistant");
    burbujaAsistente.textContent = "";

    postJSON("/api/chat", {
      mensaje: mensaje,
      texto: textoActual(),
      lang: langActual(),
      historial: historial.slice(-20),
      analisis: !!opciones.analisis,
    })
      .then(function (res) {
        var reader = res.body.getReader();
        var dec = new TextDecoder();
        var buffer = "";

        function procesarBloque(bloque) {
          bloque.split("\n").forEach(function (linea) {
            if (linea.indexOf("data: ") !== 0) return;
            var obj;
            try { obj = JSON.parse(linea.slice(6)); } catch (e) { return; }
            if (obj.delta) burbujaAsistente.textContent += obj.delta;
            if (obj.error) {
              burbujaAsistente.className += " error";
              burbujaAsistente.textContent +=
                (burbujaAsistente.textContent ? "\n" : "") + "[Error] " + obj.error;
            }
          });
          mensajesEl.scrollTop = mensajesEl.scrollHeight;
        }

        function leer() {
          return reader.read().then(function (r) {
            if (r.done) {
              historial.push({ rol: "assistant", contenido: burbujaAsistente.textContent });
              if (opciones.alTerminar) opciones.alTerminar(burbujaAsistente.textContent);
              return;
            }
            buffer += dec.decode(r.value, { stream: true });
            var idx;
            while ((idx = buffer.indexOf("\n\n")) !== -1) {
              procesarBloque(buffer.slice(0, idx));
              buffer = buffer.slice(idx + 2);
            }
            return leer();
          });
        }
        return leer();
      })
      .catch(function (e) {
        burbujaAsistente.textContent = "[Error] " + e;
      });
  }

  function extraerMarcas(texto) {
    var m = texto.match(/```json\s*([\s\S]*?)```/);
    if (!m) return null;
    try {
      var obj = JSON.parse(m[1]);
      return obj.marcas || null;
    } catch (e) { return null; }
  }

  function resolverMarcas(marcas) {
    if (!analisisActual || !analisisActual.tokens) return [];
    var res = [];
    marcas.forEach(function (m) {
      var clave = m.lema || m.texto || m.forma;
      if (!clave) return;
      analisisActual.tokens.forEach(function (t) {
        if (t.is_punct) return;
        if (t.lemma === clave || t.text === clave) {
          res.push({
            from: t.idx,
            to: t.end,
            titulo: (m.tipo ? "[" + m.tipo + "] " : "") + (m.nota || ""),
          });
        }
      });
    });
    return res;
  }

  document.querySelector("#enviar").addEventListener("click", function () {
    var m = entradaEl.value;
    entradaEl.value = "";
    enviar(m);
  });

  entradaEl.addEventListener("keydown", function (e) {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      var m = entradaEl.value;
      entradaEl.value = "";
      enviar(m);
    }
  });

  function seleccion() {
    return (window.getSelection() || "").toString().trim();
  }

  document.querySelector("#explicar-seleccion").addEventListener("click", function () {
    var sel = seleccion();
    if (!sel) {
      var aviso = crearBurbuja("assistant");
      aviso.textContent = t("sel_fragmento");
      return;
    }
    enviar(t("prompt_explicar", { sel: sel }));
  });

  document.querySelector("#etimologia").addEventListener("click", function () {
    var sel = seleccion();
    if (!sel) {
      var aviso = crearBurbuja("assistant");
      aviso.textContent = t("sel_palabra");
      return;
    }
    enviar(t("prompt_etimologia", { sel: sel }));
  });

  function aplicarMarcasDeRespuesta(textoRespuesta) {
    var marcas = extraerMarcas(textoRespuesta);
    if (marcas && marcas.length) {
      marcasResueltas = resolverMarcas(marcas);
      aplicarDecoraciones();
      var aviso = crearBurbuja("assistant");
      aviso.textContent = t("marcas_hechas", { n: marcasResueltas.length });
    }
  }

  function analizarYMarcar(prompt) {
    var texto = textoActual();
    var lang = langActual();
    postJSON("/api/analizar", { texto: texto, lang: lang })
      .then(function (r) { return r.json(); })
      .then(function (data) {
        analisisActual = data;
        marcasResueltas = null;
        aplicarDecoraciones();
        enviar(prompt, { analisis: true, alTerminar: aplicarMarcasDeRespuesta });
      })
      .catch(function (e) { console.error(e); });
  }

  document.querySelector("#revisar-analisis").addEventListener("click", function () {
    analizarYMarcar(t("prompt_revisar"));
  });

  document.querySelector("#normalizar-variantes").addEventListener("click", function () {
    analizarYMarcar(t("prompt_variantes"));
  });

  document.querySelector("#resumir").addEventListener("click", function () {
    enviar(t("prompt_resumir"));
  });

  document.querySelector("#aparato").addEventListener("click", function () {
    enviar(t("prompt_aparato"));
  });

  /* ================= Mapa conceptual (cytoscape) ================= */

  var cy = null;

  function mostrarMapa() {
    var texto = textoActual();
    var lang = langActual();
    postJSON("/api/conceptos", { texto: texto, lang: lang })
      .then(function (r) { return r.json(); })
      .then(function (datos) {
        document.querySelector("#modal-mapa").style.display = "flex";
        renderMapa(datos);
      })
      .catch(function (e) { console.error(e); });
  }

  function renderMapa(datos) {
    var maxGrado = 1;
    var maxPeso = 1;
    datos.nodos.forEach(function (n) { if (n.grado > maxGrado) maxGrado = n.grado; });
    datos.aristas.forEach(function (a) { if (a.peso > maxPeso) maxPeso = a.peso; });

    var elementos = datos.nodos.map(function (n) {
      return {
        data: {
          id: n.id,
          label: n.label,
          frecuencia: n.frecuencia,
          grado: n.grado,
          tamano: 18 + 34 * (n.grado / maxGrado),
        },
      };
    }).concat(datos.aristas.map(function (a) {
      return {
        data: {
          id: a.source + "→" + a.target,
          source: a.source,
          target: a.target,
          peso: a.peso,
          ancho: 0.8 + 2.2 * (a.peso / maxPeso),
        },
      };
    }));

    if (cy) cy.destroy();
    cy = cytoscape({
      container: document.querySelector("#cy"),
      elements: elementos,
      style: [
        { selector: "node", style: {
          "label": "data(label)",
          "width": "data(tamano)",
          "height": "data(tamano)",
          "background-color": "#2b7cd3",
          "color": "#000000",
          "text-outline-color": "#ffffff",
          "text-outline-width": 2,
          "font-size": 10,
          "text-valign": "center",
          "text-halign": "center",
        }},
        { selector: "edge", style: {
          "width": "data(ancho)",
          "line-color": "#c3c9d1",
          "opacity": 0.5,
          "curve-style": "haystack",
        }},
      ],
      layout: { name: "cose", animate: false, nodeRepulsion: 5000 },
    });

    cy.on("tap", "node", function (evt) {
      var n = evt.target.data();
      document.querySelector("#info-nodo").textContent =
        n.label + " — " + t("frecuencia") + ": " + n.frecuencia + " · " + t("grado") + ": " + n.grado;
    });
  }

  function cerrarMapa() {
    document.querySelector("#modal-mapa").style.display = "none";
    if (cy) { cy.destroy(); cy = null; }
  }

  document.querySelector("#mapa-conceptual").addEventListener("click", mostrarMapa);
  document.querySelector("#cerrar-mapa").addEventListener("click", cerrarMapa);

  /* ================= Arranque ================= */

  var guardado = localStorage.getItem("philotext_ui_lang");
  if (guardado && I18N[guardado]) uiLang = guardado;
  var selUi = document.querySelector("#ui-lang");
  if (selUi) selUi.value = uiLang;
  document.querySelector("#ui-lang").addEventListener("change", function (e) {
    uiLang = e.target.value;
    localStorage.setItem("philotext_ui_lang", uiLang);
    aplicarIdioma();
  });

  aplicarIdioma();
  inicializar(TEXTO_INICIAL);
  analizar();
})();
