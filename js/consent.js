/* Loads Google Tag Manager (Google Analytics) only after the visitor accepts. The answer stays in this browser. */
(function () {
  "use strict";
  var KEY = "projomia-analytics", GTM = "GTM-WRR46BM2";
  var ar = document.documentElement.lang.slice(0, 2) === "ar";
  var T = ar ? {
    label: "خيارات ملفات الارتباط",
    text: "هل تسمح لنا باستخدام Google Analytics لإحصاء الزيارات؟ يضع ملفات تعريف ارتباط ويرسل بيانات زيارتك إلى Google. يعمل الموقع بالطريقة نفسها في الحالتين.",
    more: "سياسة الخصوصية", yes: "موافق", no: "رفض", href: "/ar/privacy/"
  } : {
    label: "Cookie choices",
    text: "May we use Google Analytics to count visits? It sets cookies and sends details of your visit to Google. The site works the same either way.",
    more: "Privacy policy", yes: "Accept", no: "Decline", href: "/privacy/"
  };
  var bar = null, loaded = false, answer = null;

  function read() { try { return localStorage.getItem(KEY); } catch (_) { return null; } }
  function write(v) { answer = v; try { localStorage.setItem(KEY, v); } catch (_) {} }

  function load() {
    if (loaded) return;
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag("js", new Date());
    var s = document.createElement("script");
    s.async = true;
    s.src = "https://www.googletagmanager.com/gtm.js?id=" + GTM;
    document.head.appendChild(s);
  }

  function clearCookies() {
    var host = location.hostname, domains = ["", host, "." + host];
    document.cookie.split(";").forEach(function (c) {
      var name = c.split("=")[0].trim();
      if (!/^_(ga|gid|gat|gcl)/.test(name)) return;
      domains.forEach(function (d) {
        document.cookie = name + "=; Max-Age=0; path=/" + (d ? "; domain=" + d : "");
      });
    });
  }

  function choose(v) {
    write(v);
    if (bar) { bar.remove(); bar = null; }
    if (v === "yes") return load();
    clearCookies();
    if (loaded) location.reload();
  }

  function button(text, value) {
    var b = document.createElement("button");
    b.type = "button";
    b.textContent = text;
    b.addEventListener("click", function () { choose(value); });
    return b;
  }

  function ask(focus) {
    if (!bar) {
      bar = document.createElement("section");
      bar.className = "consent";
      bar.setAttribute("aria-label", T.label);
      var p = document.createElement("p"), a = document.createElement("a"), d = document.createElement("div");
      a.href = T.href; a.textContent = T.more;
      p.append(T.text + " ", a);
      d.append(button(T.no, "no"), button(T.yes, "yes"));
      bar.append(p, d);
      document.body.appendChild(bar);
    }
    if (focus) bar.querySelector("button").focus();
  }

  function ready() {
    var foot = document.querySelector("footer .wrap") || document.querySelector("footer");
    if (foot) {
      var p = document.createElement("p"), a = document.createElement("a");
      a.href = "#cookie-choices"; a.textContent = T.label; a.setAttribute("data-cookie-choices", "");
      p.appendChild(a); foot.appendChild(p);
    }
    document.addEventListener("click", function (e) {
      if (!e.target.closest || !e.target.closest("[data-cookie-choices]")) return;
      e.preventDefault(); ask(true);
    });
    if (!answer) ask(false);
  }

  answer = read();
  if (answer !== "yes" && answer !== "no") answer = null;
  if (answer === "yes") load();
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", ready); else ready();
})();
