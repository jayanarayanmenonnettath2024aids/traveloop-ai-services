# Feature Overview — Traveloop Adaptive Intelligence Engine

## 1. Travel Personality Engine

**Endpoint**: `POST /api/v1/personality/analyze`

Classifies a traveler into one of 8 personality archetypes based on budget, activity preferences, pace, and travel style:

| Personality | Profile |
|-------------|---------|
| 🎒 Backpack Explorer | Budget-conscious, authentic experiences |
| 💎 Luxury Escapist | Premium comfort and high-end stays |
| 🏛️ Culture Hunter | History, art, local traditions |
| 🍜 Food Trailblazer | Culinary-first travel experiences |
| ⚡ Weekend Hustler | Fast-paced, high-efficiency short trips |
| 🌿 Nature Nomad | Wildlife, outdoors, eco-travel |
| 🧗 Adventure Seeker | Extreme activities, adrenaline |
| 🐢 Slow Traveler | Deep immersion, unhurried exploration |

**Output**: Personality type, description, travel tags, preference weights (0–1), ideal destinations, avoid patterns.

---

## 2. Trip Intelligence Analysis

**Endpoint**: `POST /api/v1/intelligence/analyze-trip`

The primary AI engine. Accepts full trip context and returns a unified intelligence report.

### 2a. Recommendation Engine
- Suggests activities and destinations matching the traveler's personality
- Every recommendation includes: confidence score, reasoning, category, tags
- Confidence range: 0.0 (low) → 1.0 (high)

### 2b. Budget Intelligence Engine
- Risk score 0–100: how likely the trip is to exceed budget
- Detects: accommodation surges, activity overspend, transport inefficiencies
- Suggests specific savings with estimated USD amounts

### 2c. Adaptation Engine
- Activated when disruptions or adverse weather are present
- Dynamically reorders itinerary to minimize impact
- Returns: trigger, original plan, adapted plan, confidence
- Skips AI call entirely if no disruptions → zero latency cost

### 2d. Optimization Engine
- Analyzes route for backtracking and inefficiency
- Clusters nearby activities to save travel time
- Suggests transport mode switches (driver vs. scooter, bus vs. train)
- Returns: area, suggestion, benefit, priority, estimated saving

### 2e. Reasoning Engine
- Explains every major AI decision in plain English
- Generates 4-8 contextual travel insights specific to the destination
- References traveler's actual profile in explanations

### Trip Health Score
- Aggregate score 0–100 combining all engine outputs
- Labels: Excellent (85+), Good (65+), Fair (45+), Needs Attention (<45)

---

## 3. Trip Summary

**Endpoint**: `POST /api/v1/summary/generate`

Lightweight summary endpoint for dashboard cards, email notifications, and mobile apps:
- Punchy headline
- 2-3 sentence executive summary
- Key highlights and concerns
- Actionable next steps
