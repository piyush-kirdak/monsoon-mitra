
function WeatherCard(props) {
  return (
    <div className="weather-card">
      <h3>{props.title}</h3>
      <h2>{props.value}</h2>
      <p>{props.description}</p>
    </div>
  );
}

export default WeatherCard;
