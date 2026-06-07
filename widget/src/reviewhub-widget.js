/**
 * ReviewHub Embeddable Widget v1.0.0
 * Lightweight, zero-dependency review widget
 */
(function (global) {
  "use strict";

  var RH = {
    version: "1.0.0",
    initialized: false,
    configs: {},
  };

  /**
   * Initialize ReviewHub widgets on the page
   */
  RH.init = function () {
    var elements = document.querySelectorAll("[data-reviewhub-widget]");
    if (!elements.length) {
      console.warn("[ReviewHub] No widget elements found.");
      return;
    }
    for (var i = 0; i < elements.length; i++) {
      RH.mount(elements[i]);
    }
    RH.initialized = true;
  };

  /**
   * Mount a single widget
   */
  RH.mount = function (el) {
    var widgetId = el.getAttribute("data-reviewhub-widget");
    var config = RH.getConfig(widgetId);
    RH.fetchReviews(widgetId, config, function (reviews) {
      RH.render(el, config, reviews);
    });
  };

  /**
   * Fetch reviews from the API
   */
  RH.fetchReviews = function (widgetId, config, callback) {
    var apiBase = config.apiBase || "https://api.reviewhub.io";
    var url = apiBase + "/api/v1/widgets/" + widgetId + "/public";
    var params = [];
    if (config.maxReviews) params.push("limit=" + config.maxReviews);
    if (config.minRating) params.push("min_rating=" + config.minRating);
    if (params.length) url += "?" + params.join("&");

    var xhr = new XMLHttpRequest();
    xhr.open("GET", url, true);
    xhr.setRequestHeader("Content-Type", "application/json");
    xhr.onreadystatechange = function () {
      if (xhr.readyState === 4) {
        if (xhr.status === 200) {
          try {
            var data = JSON.parse(xhr.responseText);
            callback(data.reviews || data || []);
          } catch (e) {
            console.error("[ReviewHub] Parse error:", e);
            callback([]);
          }
        } else {
          console.error("[ReviewHub] API error:", xhr.status);
          callback([]);
        }
      }
    };
    xhr.send();
  };

  /**
   * Render reviews into the container element
   */
  RH.render = function (el, config, reviews) {
    RH.applyStyles(config);
    var type = config.type || "inline";

    if (type === "carousel") {
      RH.renderCarousel(el, config, reviews);
    } else if (type === "grid") {
      RH.renderGrid(el, config, reviews);
    } else if (type === "badge") {
      RH.renderBadge(el, config, reviews);
    } else {
      RH.renderInline(el, config, reviews);
    }
  };

  /**
   * Render inline list
   */
  RH.renderInline = function (el, config, reviews) {
    var container = RH.createElement("div", "rh-widget-inline");
    for (var i = 0; i < reviews.length; i++) {
      container.appendChild(RH.createReviewCard(reviews[i], config));
    }
    if (config.ctaUrl) {
      container.appendChild(RH.createCTA(config));
    }
    el.appendChild(container);
  };

  /**
   * Render carousel
   */
  RH.renderCarousel = function (el, config, reviews) {
    var wrapper = RH.createElement("div", "rh-widget-carousel-wrapper");
    var container = RH.createElement("div", "rh-widget-carousel");
    var currentIndex = 0;

    function showItem(index) {
      var items = container.querySelectorAll(".rh-carousel-item");
      for (var i = 0; i < items.length; i++) {
        items[i].style.display = i === index ? "block" : "none";
      }
    }

    for (var j = 0; j < reviews.length; j++) {
      var item = RH.createElement("div", "rh-carousel-item");
      item.appendChild(RH.createReviewCard(reviews[j], config));
      item.style.display = j === 0 ? "block" : "none";
      container.appendChild(item);
    }

    var nav = RH.createElement("div", "rh-carousel-nav");
    var prevBtn = RH.createElement("button", "rh-carousel-prev");
    prevBtn.innerHTML = "&larr;";
    prevBtn.onclick = function () {
      currentIndex = (currentIndex - 1 + reviews.length) % reviews.length;
      showItem(currentIndex);
    };
    var nextBtn = RH.createElement("button", "rh-carousel-next");
    nextBtn.innerHTML = "&rarr;";
    nextBtn.onclick = function () {
      currentIndex = (currentIndex + 1) % reviews.length;
      showItem(currentIndex);
    };
    nav.appendChild(prevBtn);
    nav.appendChild(nextBtn);

    wrapper.appendChild(container);
    wrapper.appendChild(nav);
    el.appendChild(wrapper);
  };

  /**
   * Render grid
   */
  RH.renderGrid = function (el, config, reviews) {
    var container = RH.createElement("div", "rh-widget-grid");
    for (var i = 0; i < reviews.length; i++) {
      var card = RH.createElement("div", "rh-grid-item");
      card.appendChild(RH.createReviewCard(reviews[i], config));
      container.appendChild(card);
    }
    el.appendChild(container);
  };

  /**
   * Render badge (summary only)
   */
  RH.renderBadge = function (el, config, reviews) {
    var total = reviews.length;
    var avgRating = 0;
    if (total > 0) {
      var sum = 0;
      for (var i = 0; i < reviews.length; i++) {
        sum += reviews[i].rating || 0;
      }
      avgRating = (sum / total).toFixed(1);
    }
    var badge = RH.createElement("a", "rh-badge");
    badge.href = config.ctaUrl || "#";
    badge.target = "_blank";
    var starsHtml = RH.renderStars(parseFloat(avgRating));
    badge.innerHTML =
      "<div class=\"rh-badge-score\">" + avgRating + "</div>" +
      "<div class=\"rh-badge-stars\">" + starsHtml + "</div>" +
      "<div class=\"rh-badge-count\">" + total + " reviews</div>";
    el.appendChild(badge);
  };

  /**
   * Create a review card element
   */
  RH.createReviewCard = function (review, config) {
    var card = RH.createElement("div", "rh-review-card");

    var header = RH.createElement("div", "rh-review-header");
    if (config.showAvatar) {
      var avatar = RH.createElement("div", "rh-review-avatar");
      avatar.textContent = (review.author_name || "A").charAt(0).toUpperCase();
      header.appendChild(avatar);
    }
    var meta = RH.createElement("div", "rh-review-meta");
    var name = RH.createElement("div", "rh-review-name");
    name.textContent = review.author_name || "Anonymous";
    meta.appendChild(name);
    if (config.showRating) {
      var stars = RH.createElement("div", "rh-review-stars");
      stars.innerHTML = RH.renderStars(review.rating || 0);
      meta.appendChild(stars);
    }
    header.appendChild(meta);
    card.appendChild(header);

    if (review.title) {
      var titleEl = RH.createElement("div", "rh-review-title");
      titleEl.textContent = review.title;
      card.appendChild(titleEl);
    }

    var body = RH.createElement("div", "rh-review-body");
    body.textContent = review.content || "";
    card.appendChild(body);

    var footer = RH.createElement("div", "rh-review-footer");
    if (config.showDate && review.created_at) {
      var date = RH.createElement("span", "rh-review-date");
      date.textContent = RH.formatDate(review.created_at);
      footer.appendChild(date);
    }
    if (review.source) {
      var source = RH.createElement("span", "rh-review-source");
      source.textContent = review.source;
      footer.appendChild(source);
    }
    card.appendChild(footer);

    return card;
  };

  /**
   * Create CTA element
   */
  RH.createCTA = function (config) {
    var cta = RH.createElement("a", "rh-cta");
    cta.href = config.ctaUrl || "#";
    cta.textContent = config.ctaText || "Write a Review";
    cta.target = "_blank";
    return cta;
  };

  /**
   * Render star SVG icons
   */
  RH.renderStars = function (rating) {
    var html = "";
    for (var i = 1; i <= 5; i++) {
      var filled = i <= Math.round(rating);
      html += filled ? "★" : "☆";
    }
    return html;
  };

  /**
   * Helper: create element with class
   */
  RH.createElement = function (tag, className) {
    var el = document.createElement(tag);
    if (className) el.className = className;
    return el;
  };

  /**
   * Format date to readable string
   */
  RH.formatDate = function (dateStr) {
    var date = new Date(dateStr);
    var months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
    return months[date.getMonth()] + " " + date.getDate() + ", " + date.getFullYear();
  };

  /**
   * Apply widget styles
   */
  RH.applyStyles = function (config) {
    var styleId = "rh-widget-styles";
    if (document.getElementById(styleId)) return;

    var accent = config.accentColor || "#6366f1";
    var isDark = config.theme === "dark";

    var css =
      ".rh-widget-inline,.rh-widget-grid,.rh-widget-carousel,.rh-widget-carousel-wrapper,.rh-badge *{box-sizing:border-box}" +
      ".rh-widget-inline{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;max-width:600px}" +
      ".rh-review-card{background:" + (isDark ? "#1f2937" : "#fff") + ";border:1px solid " + (isDark ? "#374151" : "#e5e7eb") + ";border-radius:12px;padding:16px;margin-bottom:12px}" +
      ".rh-review-header{display:flex;align-items:center;gap:12px;margin-bottom:8px}" +
      ".rh-review-avatar{width:40px;height:40px;border-radius:50%;background:" + accent + ";color:#fff;display:flex;align-items:center;justify-content:center;font-weight:600;font-size:16px;flex-shrink:0}" +
      ".rh-review-name{font-weight:600;color:" + (isDark ? "#f9fafb" : "#111827") + ";font-size:14px}" +
      ".rh-review-stars{color:#f59e0b;font-size:14px;letter-spacing:2px}" +
      ".rh-review-title{font-weight:600;color:" + (isDark ? "#f3f4f6" : "#1f2937") + ";font-size:15px;margin-bottom:6px}" +
      ".rh-review-body{color:" + (isDark ? "#d1d5db" : "#4b5563") + ";font-size:14px;line-height:1.6}" +
      ".rh-review-footer{margin-top:8px;display:flex;gap:12px;font-size:12px;color:" + (isDark ? "#9ca3af" : "#9ca3af") + "}" +
      ".rh-widget-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));gap:12px}" +
      ".rh-grid-item{display:flex}" +
      ".rh-grid-item .rh-review-card{flex:1}" +
      ".rh-widget-carousel-wrapper{position:relative}" +
      ".rh-widget-carousel{overflow:hidden}" +
      ".rh-carousel-nav{display:flex;justify-content:center;gap:8px;margin-top:12px}" +
      ".rh-carousel-nav button{background:" + accent + ";color:#fff;border:none;border-radius:6px;padding:8px 16px;cursor:pointer;font-size:14px}" +
      ".rh-badge{display:inline-flex;align-items:center;gap:8px;padding:8px 16px;background:" + (isDark ? "#1f2937" : "#fff") + ";border:1px solid " + (isDark ? "#374151" : "#e5e7eb") + ";border-radius:8px;text-decoration:none;color:inherit;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif}" +
      ".rh-badge-score{font-weight:700;font-size:18px;color:" + accent + "}" +
      ".rh-badge-stars{color:#f59e0b;font-size:14px}" +
      ".rh-badge-count{font-size:12px;color:#9ca3af}" +
      ".rh-cta{display:inline-block;margin-top:12px;padding:10px 24px;background:" + accent + ";color:#fff;border-radius:8px;text-decoration:none;font-weight:600;font-size:14px}";

    var style = document.createElement("style");
    style.id = styleId;
    style.textContent = css;
    document.head.appendChild(style);
  };

  /**
   * Get widget configuration
   */
  RH.getConfig = function (widgetId) {
    return RH.configs[widgetId] || {
      type: "inline",
      maxReviews: 10,
      minRating: 1,
      showAvatar: true,
      showDate: true,
      showRating: true,
      theme: "light",
      accentColor: "#6366f1",
    };
  };

  /**
   * Public API: configure a widget
   */
  RH.config = function (widgetId, config) {
    RH.configs[widgetId] = RH.merge(RH.getConfig(widgetId), config);
  };

  /**
   * Simple object merge
   */
  RH.merge = function (target, source) {
    var result = {};
    for (var key in target) {
      if (target.hasOwnProperty(key)) result[key] = target[key];
    }
    for (var k in source) {
      if (source.hasOwnProperty(k)) result[k] = source[k];
    }
    return result;
  };

  // Auto-init on load
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", RH.init);
  } else {
    RH.init();
  }

  // Expose globally
  global.ReviewHub = global.RH = RH;
})(typeof window !== "undefined" ? window : this);
