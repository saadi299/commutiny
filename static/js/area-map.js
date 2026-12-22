// Draws a campus pin and rough home areas on an OpenStreetMap map.
// Each map is a <div class="map" data-map="ID"> with a matching
// <script type="application/json" id="ID"> made by Django's json_script.
(function () {
  "use strict";

  var NAVY = "#003c71";
  var BLUE = "#0077ca";
  var ORANGE = "#e75d2a";

  function pinIcon(colour, label) {
    return L.divIcon({
      className: "",
      html:
        '<span style="display:grid;place-items:center;width:34px;height:34px;border-radius:999px;' +
        "background:" + colour + ';color:#fff;border:3px solid #fff;box-shadow:0 4px 14px rgba(0,43,82,.35);' +
        'font:700 12px Inter,sans-serif">' + label + "</span>",
      iconSize: [34, 34],
      iconAnchor: [17, 17],
    });
  }

  function escapeHtml(text) {
    var div = document.createElement("div");
    div.textContent = String(text);
    return div.innerHTML;
  }

  function draw(el) {
    var source = document.getElementById(el.dataset.map);
    if (!source || typeof L === "undefined") return;
    var data = JSON.parse(source.textContent);
    var map = L.map(el, { scrollWheelZoom: false, zoomControl: true });
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 17,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
    }).addTo(map);

    var bounds = [];
    if (data.campus) {
      L.marker(data.campus.point, { icon: pinIcon(ORANGE, "★"), title: data.campus.name, zIndexOffset: 1000 })
        .addTo(map)
        .bindPopup("<strong>" + escapeHtml(data.campus.name) + "</strong><br>Campus");
      bounds.push(data.campus.point);
    }
    if (data.me) {
      L.circle(data.me, { radius: data.radius, color: NAVY, weight: 2, fillColor: NAVY, fillOpacity: 0.12, dashArray: "4 6" })
        .addTo(map)
        .bindPopup("Your area");
      bounds.push(data.me);
    }
    var layers = {};
    (data.people || []).forEach(function (person) {
      var circle = L.circle(person.point, { radius: data.radius, color: BLUE, weight: 2, fillColor: BLUE, fillOpacity: 0.16 }).addTo(map);
      var detail = person.score !== undefined ? person.score + "/100 match" : person.role;
      circle.bindPopup("<strong>" + escapeHtml(person.name) + "</strong><br>" + escapeHtml(detail) + "<br><small>Rough area only</small>");
      circle.on("click", function () {
        var card = document.querySelector('[data-person="' + person.id + '"]');
        if (card) card.scrollIntoView({ behavior: "smooth", block: "center" });
      });
      layers[person.id] = circle;
      bounds.push(person.point);
    });

    if (bounds.length > 1) {
      map.fitBounds(bounds, { padding: [36, 36], maxZoom: 13 });
    } else if (bounds.length === 1) {
      map.setView(bounds[0], 12);
    } else {
      map.setView([43.7, -79.4], 9);
    }

    document.querySelectorAll("[data-person]").forEach(function (card) {
      var circle = layers[card.dataset.person];
      if (!circle) return;
      card.addEventListener("mouseenter", function () {
        circle.setStyle({ fillOpacity: 0.4, weight: 3 });
        circle.bringToFront();
      });
      card.addEventListener("mouseleave", function () {
        circle.setStyle({ fillOpacity: 0.16, weight: 2 });
      });
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll("[data-map]").forEach(draw);
  });
})();
