const form = document.getElementById('distanceForm');
const originInput = document.getElementById('origin');
const destinationInput = document.getElementById('destination');
const resultSection = document.getElementById('result');
const distanceText = document.getElementById('distanceText');
const routeText = document.getElementById('routeText');
const mapLink = document.getElementById('mapLink');
const errorBox = document.getElementById('error');

const NOMINATIM_BASE = '/api/geocode';

form.addEventListener('submit', event => {
  event.preventDefault();
  errorBox.classList.add('hidden');
  resultSection.classList.add('hidden');

  const originQuery = originInput.value.trim();
  const destinationQuery = destinationInput.value.trim();

  if (!originQuery || !destinationQuery) {
    showError('출발지와 도착지를 모두 입력해 주세요.');
    return;
  }

  Promise.all([
    geocodePlace(originQuery),
    geocodePlace(destinationQuery)
  ])
    .then(([origin, destination]) => {
      if (!origin) {
        throw new Error('출발지를 찾을 수 없습니다. 정확한 주소나 장소명을 입력해 주세요.');
      }
      if (!destination) {
        throw new Error('도착지를 찾을 수 없습니다. 정확한 주소나 장소명을 입력해 주세요.');
      }

      const distanceKm = calculateDistance(origin.lat, origin.lon, destination.lat, destination.lon);
      const formattedDistance = distanceKm >= 1
        ? `${distanceKm.toFixed(2)} km`
        : `${(distanceKm * 1000).toFixed(0)} m`;

      distanceText.textContent = `총 거리: ${formattedDistance}`;
      routeText.textContent = `출발지: ${origin.displayName} → 도착지: ${destination.displayName}`;
      mapLink.href = createOsmDirectionsLink(origin, destination);
      mapLink.textContent = '지도에서 보기';
      resultSection.classList.remove('hidden');
    })
    .catch(showError);
});

function geocodePlace(query) {
  const params = new URLSearchParams({
    q: query,
    format: 'json',
    addressdetails: '1',
    limit: '1'
  });

  return fetch(`${NOMINATIM_BASE}?${params.toString()}`, {
    headers: {
      'Accept': 'application/json'
    }
  })
    .then(response => {
      if (!response.ok) {
        throw new Error('검색 서버에서 응답을 받지 못했습니다. 잠시 후 다시 시도해 주세요.');
      }
      return response.json();
    })
    .then(results => {
      if (!Array.isArray(results) || results.length === 0) {
        return null;
      }

      const place = results[0];
      return {
        lat: parseFloat(place.lat),
        lon: parseFloat(place.lon),
        displayName: place.display_name
      };
    });
}

function calculateDistance(lat1, lon1, lat2, lon2) {
  const toRadians = degrees => degrees * Math.PI / 180;
  const R = 6371;
  const dLat = toRadians(lat2 - lat1);
  const dLon = toRadians(lon2 - lon1);
  const a = Math.sin(dLat / 2) ** 2
    + Math.cos(toRadians(lat1)) * Math.cos(toRadians(lat2)) * Math.sin(dLon / 2) ** 2;
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
}

function createOsmDirectionsLink(origin, destination) {
  const route = `${origin.lat},${origin.lon};${destination.lat},${destination.lon}`;
  return `https://www.openstreetmap.org/directions?engine=osrm_car&route=${encodeURIComponent(route)}`;
}

function showError(error) {
  errorBox.textContent = error?.message || String(error);
  errorBox.classList.remove('hidden');
}
