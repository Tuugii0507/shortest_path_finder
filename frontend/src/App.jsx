import { useEffect, useState } from "react";
import { getRoute, geocodePlace, reverseGeocode } from "./services/api";

const App = () => {
  const [routeData, setRouteData] = useState(null);

  useEffect(() => {
    getRoute({
      from: [37.5665, 126.978],
      to: [37.5512, 126.9882],
      algorithm: "dijkstra",
    })
      .then(setRouteData)
      .catch(console.error);
  }, []);

  return <pre>{JSON.stringify(routeData, null, 2)}</pre>;
};

export default App;