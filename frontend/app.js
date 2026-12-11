const API_BASE = "https://smart-diet-plan-nutition-management.onrender.com";

let token = localStorage.getItem("token");
let macroChart = null;
let showingLogin = false;

const logDateInput = document.getElementById("log-date");
logDateInput.value = todayLocal();

function todayLocal() {
  const d = new Date();
  return new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
}

// Calls the backend, adds the token, and turns errors into readable messages.
async function api(path, options = {}) {
  const headers = { ...(options.headers || {}) };
  if (token) headers["Authorization"] = `Bearer ${token}`;

  const res = await fetch(API + path, { ...options, headers });
  const data = await res.json().catch(() => ({}));

  if (res.status === 401 && token) {
    logout();
    throw new Error("Your session expired. Please log in again.");
  }
  if (!res.ok) {
    const msg = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
    throw new Error(msg);
  }
  return data;
}

function saveToken(newToken) {
  token = newToken;
  localStorage.setItem("token", newToken);
}

// Shows either the app (when logged in) or the signup/login screen.
function renderScreen(isIn) {
  document.getElementById("logout-btn").hidden = !isIn;
  document.getElementById("signup-section").hidden = isIn || showingLogin;
  document.getElementById("login-section").hidden = isIn || !showingLogin;
  document.querySelectorAll(".app").forEach(el => el.hidden = !isIn);
}

async function enterApp() {
  renderScreen(true);
  await Promise.all([loadMe(), loadFoods(), loadSummary(), loadMeals()]);
}

function logout() {
  token = null;
  localStorage.removeItem("token");
  if (macroChart) { macroChart.destroy(); macroChart = null; }
  renderScreen(false);
}

document.getElementById("logout-btn").addEventListener("click", logout);

document.getElementById("show-login").addEventListener("click", (e) => {
  e.preventDefault();
  showingLogin = true;
  renderScreen(false);
});

document.getElementById("show-signup").addEventListener("click", (e) => {
  e.preventDefault();
  showingLogin = false;
  renderScreen(false);
});

document.getElementById("signup-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const body = {
    email: fd.get("email"),
    password: fd.get("password"),
    name: fd.get("name"),
    age: parseInt(fd.get("age")),
    sex: fd.get("sex"),
    height_cm: parseFloat(fd.get("height_cm")),
    weight_kg: parseFloat(fd.get("weight_kg")),
    activity: fd.get("activity"),
    goal: fd.get("goal"),
  };
  try {
    const data = await api("/auth/signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    saveToken(data.access_token);
    e.target.reset();
    await enterApp();
  } catch (err) {
    alert(err.message);
  }
});

document.getElementById("login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  // The login endpoint expects form-encoded data; "username" carries the email.
  const body = new URLSearchParams({ username: fd.get("email"), password: fd.get("password") });
  try {
    const data = await api("/auth/login", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body,
    });
    saveToken(data.access_token);
    e.target.reset();
    await enterApp();
  } catch (err) {
    alert(err.message);
  }
});

async function loadMe() {
  const me = await api("/me");
  const t = me.targets;
  document.getElementById("welcome").textContent = `Welcome, ${me.name}`;
  document.getElementById("targets").innerHTML = `
    <ul>
      <li>Calories: ${t.estimated_calories} kcal</li>
      <li>Protein: ${t.protein_g} g</li>
      <li>Carbs: ${t.carbs_g} g</li>
      <li>Fat: ${t.fat_g} g</li>
    </ul>
    <p class="note">${t.note}</p>
  `;
}

async function loadFoods() {
  const foods = await api("/foods");
  const select = document.getElementById("food-select");
  select.innerHTML = "";
  foods.forEach(food => {
    const opt = document.createElement("option");
    opt.value = food.id;
    opt.textContent = `${food.name} (${food.serving}, ${food.calories} kcal)`;
    select.appendChild(opt);
  });
}

async function loadSummary() {
  const date = logDateInput.value;
  let data;
  try {
    data = await api(`/summary/${date}`);
  } catch (err) {
    alert(err.message);
    return;
  }

  const c = data.consumed;
  const t = data.targets;
  document.getElementById("summary-text").innerHTML = `
    <p><strong>Calories:</strong> ${c.calories} / ${t.calories} kcal</p>
  `;

  const ctx = document.getElementById("macro-chart");
  if (macroChart) macroChart.destroy();
  macroChart = new Chart(ctx, {
    type: "bar",
    data: {
      labels: ["Protein (g)", "Carbs (g)", "Fat (g)"],
      datasets: [
        { label: "Consumed", data: [c.protein_g, c.carbs_g, c.fat_g], backgroundColor: "#2e7d32" },
        { label: "Target", data: [t.protein_g, t.carbs_g, t.fat_g], backgroundColor: "#bdbdbd" },
      ],
    },
    options: { scales: { y: { beginAtZero: true } } },
  });
}

// Shows each meal's foods for the selected date. Errors appear inside the card.
async function loadMeals() {
  const date = logDateInput.value;
  const box = document.getElementById("meals");
  const names = { breakfast: "Breakfast", lunch: "Lunch", dinner: "Dinner", snack: "Snack" };
  try {
    const meals = await api(`/logs/${date}`);
    box.innerHTML = Object.keys(names).map(key => {
      const items = meals[key];
      const list = items.length
        ? "<ul>" + items.map(i => `<li>${i.name} x ${i.servings} (${i.calories} kcal)</li>`).join("") + "</ul>"
        : "<p class='note'>Nothing logged</p>";
      return `<h3>${names[key]}</h3>${list}`;
    }).join("");
  } catch (err) {
    box.innerHTML = `<p class='note'>Could not load meals: ${err.message}</p>`;
  }
}

document.getElementById("log-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const fd = new FormData(e.target);
  const body = {
    food_id: parseInt(fd.get("food_id")),
    log_date: fd.get("log_date"),
    meal: fd.get("meal"),
    servings: parseFloat(fd.get("servings")),
  };
  try {
    await api("/logs", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    loadSummary();
    loadMeals();
  } catch (err) {
    alert(err.message);
  }
});

logDateInput.addEventListener("change", () => {
  loadSummary();
  loadMeals();
});

// On page load, go straight to the app if a saved token exists.
if (token) {
  enterApp().catch(() => logout());
} else {
  renderScreen(false);
}