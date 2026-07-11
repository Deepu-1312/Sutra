import math
import random
import numpy as np
import pandas as pd
import h3
from datetime import datetime, timedelta
from app.core.database import get_db

def run_knox_test(crime_head: str = "burglary", s_dist_m: float = 400.0, t_diff_days: float = 7.0, num_perms: int = 199):
    """
    Performs the Knox space-time interaction test.
    Checks if incidents cluster closer in space and time than would be expected by chance.
    Returns:
      observed_close_pairs: count of pairs close in both space and time.
      expected_mean: average close pairs under permutation.
      p_value: statistical significance.
      conclusion: advisory text.
    """
    db = get_db()
    
    # Fetch incident locations and times
    query = """
        SELECT lat, lon, datetime_occurrence as dt
        FROM incidents
        WHERE crime_head = ? AND datetime_occurrence IS NOT NULL
        ORDER BY datetime_occurrence DESC
        LIMIT 1000 -- limit to recent incidents for fast calculation
    """
    df = db.execute(query, [crime_head]).fetchdf()
    
    if len(df) < 10:
        return {
            "observed_close_pairs": 0,
            "expected_mean": 0.0,
            "p_value": 1.0,
            "conclusion": "Insufficient data to run Knox test."
        }
        
    lats = df['lat'].values
    lons = df['lon'].values
    # Parse datetimes
    times = []
    for t in df['dt']:
        if isinstance(t, str):
            times.append(datetime.fromisoformat(t.replace('Z', '')))
        else:
            times.append(pd.to_datetime(t).to_pydatetime())
            
    n = len(times)
    
    # Helper to calculate approximate distance in meters (haversine)
    def haversine_m(lat1, lon1, lat2, lon2):
        R = 6371000.0  # Earth radius in meters
        phi1 = math.radians(lat1)
        phi2 = math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lon2 - lon1)
        a = math.sin(dphi/2.0)**2 + math.cos(phi1)*math.cos(phi2)*math.sin(dlambda/2.0)**2
        c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
        return R * c

    # Calculate spatial distances (only computed once)
    # To optimize, we compute all pairwise spatial flags (True if <= s_dist_m)
    spatial_close = np.zeros((n, n), dtype=bool)
    for i in range(n):
        for j in range(i + 1, n):
            d = haversine_m(lats[i], lons[i], lats[j], lons[j])
            if d <= s_dist_m:
                spatial_close[i, j] = True
                spatial_close[j, i] = True

    # Helper to count close pairs
    def count_close_pairs(shuffled_times):
        count = 0
        for i in range(n):
            for j in range(i + 1, n):
                if spatial_close[i, j]:
                    t_diff = abs((shuffled_times[i] - shuffled_times[j]).total_seconds()) / 86400.0
                    if t_diff <= t_diff_days:
                        count += 1
        return count

    # Observed count
    observed = count_close_pairs(times)
    
    # Permutations (Monte Carlo)
    perm_counts = []
    rng = random.Random(42) # Seeded for determinism
    
    for _ in range(num_perms):
        shuffled = list(times)
        rng.shuffle(shuffled)
        perm_counts.append(count_close_pairs(shuffled))
        
    perm_counts = np.array(perm_counts)
    expected_mean = float(np.mean(perm_counts))
    
    # Calculate p-value: fraction of permutations with count >= observed
    # (plus 1 for the observed itself in standard Knox formula)
    greater_or_equal = np.sum(perm_counts >= observed)
    p_value = float((greater_or_equal + 1) / (num_perms + 1))
    
    if p_value < 0.05:
        conclusion = f"Significant near-repeat pattern detected (p={p_value:.3f}). Incidents are co-clustering within {s_dist_m}m and {t_diff_days} days. Proactive patrol reinforcement is advised."
    else:
        conclusion = f"No statistically significant space-time clustering (p={p_value:.3f}). Distribution is consistent with random spatial/temporal dispersion."
        
    return {
        "observed_close_pairs": observed,
        "expected_mean": round(expected_mean, 2),
        "p_value": round(p_value, 4),
        "conclusion": conclusion
    }


def generate_hawkes_forecast(crime_head: str = "burglary", horizon_days: int = 7):
    """
    Computes a 7-day Hawkes/ETAS forward risk forecast per H3 hex (res 8).
    Risk = Baseline + Self-excitation from recent incidents:
      λ_i = μ_i + Σ α * exp(-β * dt)
    """
    db = get_db()
    
    # Fetch all incidents for this crime type
    query = """
        SELECT lat, lon, datetime_occurrence as dt
        FROM incidents
        WHERE crime_head = ? AND datetime_occurrence IS NOT NULL
    """
    df = db.execute(query, [crime_head]).fetchdf()
    
    if len(df) < 5:
        return {"forecasts": [], "method": "Hawkes Process"}
        
    # Map to H3 res 8
    df['h3_index'] = df.apply(lambda r: h3.latlng_to_cell(r['lat'], r['lon'], 8), axis=1)
    
    # Parse dates
    df['parsed_dt'] = pd.to_datetime(df['dt'])
    max_date = df['parsed_dt'].max()
    
    # Hawkes parameters
    alpha = 0.4  # Excitation amplitude
    beta = 0.1   # Decay rate (half-life of ~7 days)
    
    # 1. Compute Baselines: Average weekly incidents per hex
    # Duration in weeks
    min_date = df['parsed_dt'].min()
    total_weeks = max(1.0, (max_date - min_date).days / 7.0)
    
    baseline_counts = df.groupby('h3_index').size()
    baselines = (baseline_counts / total_weeks).to_dict()
    
    # 2. Compute Self-excitation
    # Only incidents in the last 30 days contribute to current excitation
    cutoff_date = max_date - timedelta(days=30)
    recent_df = df[df['parsed_dt'] >= cutoff_date]
    
    excitation = {}
    for _, row in recent_df.iterrows():
        hex_idx = row['h3_index']
        dt_days = (max_date - row['parsed_dt']).total_seconds() / 86400.0
        # Exponential decay
        exc_val = alpha * math.exp(-beta * dt_days)
        
        # Add to the hex itself
        excitation[hex_idx] = excitation.get(hex_idx, 0.0) + exc_val
        
        # Add a fraction of excitation to 1-hop ring neighbors (spatial diffusion)
        neighbors = h3.grid_disk(hex_idx, 1)
        for n_hex in neighbors:
            if n_hex != hex_idx:
                # 20% spatial diffusion to neighbors
                excitation[n_hex] = excitation.get(n_hex, 0.0) + (exc_val * 0.2)
                
    # Combine baseline and excitation to get predicted risk
    all_hexes = set(baselines.keys()).union(excitation.keys())
    
    forecasts = []
    for h in all_hexes:
        mu = baselines.get(h, 0.0)
        exc = excitation.get(h, 0.0)
        risk = mu + exc
        
        # Get coordinates for the hex centroid
        lat, lon = h3.cell_to_latlng(h)
        boundary = h3.cell_to_boundary(h)
        boundary_lonlat = [[pt[1], pt[0]] for pt in boundary]
        boundary_lonlat.append(boundary_lonlat[0])
        
        forecasts.append({
            "h3_index": h,
            "lat": lat,
            "lon": lon,
            "boundary": boundary_lonlat,
            "baseline_risk": round(mu, 4),
            "recent_excitation": round(exc, 4),
            "risk_score": round(risk, 4),
        })
        
    # Sort by risk score descending
    forecasts.sort(key=lambda x: x["risk_score"], reverse=True)
    
    # Return top 200 hexes to display in frontend
    return forecasts[:200]
