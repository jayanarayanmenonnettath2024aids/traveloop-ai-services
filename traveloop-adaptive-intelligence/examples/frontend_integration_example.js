/**
 * Traveloop Adaptive Intelligence Engine
 * Frontend Integration Examples
 *
 * This file demonstrates how to call the Traveloop AI Engine
 * from a JavaScript/TypeScript frontend using both fetch and axios.
 *
 * Base URL: http://localhost:8000 (development)
 *           https://your-ai-engine.domain.com (production)
 */

const BASE_URL = process.env.REACT_APP_AI_ENGINE_URL || 'http://localhost:8000';
const API_V1 = `${BASE_URL}/api/v1`;

// ============================================================
// 1. PERSONALITY ANALYSIS — Fetch Example
// ============================================================

async function analyzePersonality(travelerData) {
  try {
    const response = await fetch(`${API_V1}/personality/analyze`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        budget_range_usd: travelerData.budget,
        preferred_activities: travelerData.activities,
        pace_preference: travelerData.pace,          // "relaxed" | "moderate" | "fast" | "intense"
        luxury_preference: travelerData.luxury,       // "budget" | "mid_range" | "luxury" | "ultra_luxury"
        group_type: travelerData.groupType,           // "solo" | "couple" | "family" | "friends"
        food_interest: travelerData.foodInterest,
        travel_duration_days: travelerData.durationDays,
        additional_notes: travelerData.notes || null,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.message || 'Personality analysis failed');
    }

    const data = await response.json();
    console.log('Personality Type:', data.personality_type);
    console.log('Travel Tags:', data.travel_tags);
    return data;

  } catch (error) {
    console.error('Personality API Error:', error);
    throw error;
  }
}

// ============================================================
// 2. TRIP INTELLIGENCE — Fetch Example
// ============================================================

async function analyzeTripIntelligence(tripData) {
  try {
    const response = await fetch(`${API_V1}/intelligence/analyze-trip`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        destination: tripData.destination,
        trip_duration_days: tripData.durationDays,
        total_budget_usd: tripData.budget,
        group_type: tripData.groupType || 'solo',
        group_size: tripData.groupSize || 1,
        personality_type: tripData.personalityType || null,
        pace_preference: tripData.pace || 'moderate',
        luxury_preference: tripData.luxury || 'mid_range',
        preferred_activities: tripData.activities || [],
        travel_constraints: tripData.constraints || [],
        itinerary: tripData.itinerary || [],
        activities: tripData.activityDetails || [],
        weather_conditions: tripData.weather || [],
        disruptions: tripData.disruptions || [],
        additional_context: tripData.notes || null,
      }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.message || 'Trip analysis failed');
    }

    const intelligence = await response.json();

    // Access key fields
    console.log('Trip Health Score:', intelligence.trip_health_score);
    console.log('Health Status:', intelligence.trip_health_status);
    console.log('Budget Risk:', intelligence.budget_analysis.risk_score);
    console.log('Recommendations:', intelligence.recommendations.length);
    console.log('Adaptations:', intelligence.adaptations.length);

    return intelligence;

  } catch (error) {
    console.error('Intelligence API Error:', error);
    throw error;
  }
}

// ============================================================
// 3. TRIP SUMMARY — Fetch Example
// ============================================================

async function generateTripSummary(summaryData) {
  const response = await fetch(`${API_V1}/summary/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      destination: summaryData.destination,
      trip_duration_days: summaryData.durationDays,
      total_budget_usd: summaryData.budget,
      highlights: summaryData.highlights || [],
      personality_type: summaryData.personalityType || null,
      group_type: summaryData.groupType || 'solo',
      trip_health_score: summaryData.healthScore || null,
      budget_risk_score: summaryData.budgetRiskScore || null,
    }),
  });

  if (!response.ok) throw new Error('Summary generation failed');
  return response.json();
}

// ============================================================
// 4. HEALTH CHECK — Verify Service is Running
// ============================================================

async function checkHealth() {
  const response = await fetch(`${BASE_URL}/health`);
  const health = await response.json();
  console.log('AI Engine Status:', health.status);
  console.log('AI Provider:', health.ai_provider);
  return health;
}

// ============================================================
// 5. AXIOS EXAMPLES
// ============================================================

// Install: npm install axios
// import axios from 'axios';

const axiosExamples = {

  // Personality Analysis with Axios
  personalityWithAxios: async (travelerData) => {
    const { data } = await axios.post(`${API_V1}/personality/analyze`, {
      budget_range_usd: travelerData.budget,
      preferred_activities: travelerData.activities,
      pace_preference: travelerData.pace,
      luxury_preference: travelerData.luxury,
      group_type: travelerData.groupType,
      travel_duration_days: travelerData.durationDays,
    });
    return data;
  },

  // Trip Intelligence with Axios + Error Handling
  tripIntelligenceWithAxios: async (tripData) => {
    try {
      const { data } = await axios.post(
        `${API_V1}/intelligence/analyze-trip`,
        tripData,
        {
          timeout: 90000, // 90 second timeout (AI analysis can take time)
          headers: { 'Content-Type': 'application/json' },
        }
      );
      return data;
    } catch (error) {
      if (error.response) {
        // API returned an error response
        console.error('API Error:', error.response.data);
        throw new Error(error.response.data.message || 'Intelligence analysis failed');
      } else if (error.code === 'ECONNABORTED') {
        throw new Error('AI analysis timed out. Please try again.');
      }
      throw error;
    }
  },

  // Summary with Axios
  summaryWithAxios: async (summaryData) => {
    const { data } = await axios.post(`${API_V1}/summary/generate`, summaryData);
    return data;
  },
};

// ============================================================
// 6. REACT HOOK EXAMPLE
// ============================================================

/**
 * Custom React hook for trip intelligence analysis.
 * Usage: const { data, loading, error, analyze } = useTripIntelligence();
 */
function useTripIntelligence() {
  const [data, setData] = React.useState(null);
  const [loading, setLoading] = React.useState(false);
  const [error, setError] = React.useState(null);

  const analyze = React.useCallback(async (tripData) => {
    setLoading(true);
    setError(null);
    try {
      const result = await analyzeTripIntelligence(tripData);
      setData(result);
      return result;
    } catch (err) {
      setError(err.message);
      throw err;
    } finally {
      setLoading(false);
    }
  }, []);

  return { data, loading, error, analyze };
}

// ============================================================
// 7. FULL WORKFLOW EXAMPLE
// ============================================================

/**
 * Complete workflow: personality → intelligence → summary
 */
async function fullTraveloopWorkflow(traveler, trip) {
  // Step 1: Analyze personality
  console.log('Step 1: Analyzing personality...');
  const personality = await analyzePersonality(traveler);

  // Step 2: Run full trip intelligence with personality context
  console.log('Step 2: Running trip intelligence...');
  const intelligence = await analyzeTripIntelligence({
    ...trip,
    personalityType: personality.personality_type,
  });

  // Step 3: Generate summary using scores from intelligence
  console.log('Step 3: Generating trip summary...');
  const summary = await generateTripSummary({
    destination: trip.destination,
    durationDays: trip.durationDays,
    budget: trip.budget,
    personalityType: personality.personality_type,
    groupType: trip.groupType,
    healthScore: intelligence.trip_health_score,
    budgetRiskScore: intelligence.budget_analysis.risk_score,
    highlights: intelligence.recommendations.slice(0, 4).map(r => r.activity),
  });

  return { personality, intelligence, summary };
}

export {
  analyzePersonality,
  analyzeTripIntelligence,
  generateTripSummary,
  checkHealth,
  axiosExamples,
  useTripIntelligence,
  fullTraveloopWorkflow,
};
