# Build data\Crop_recommendation.csv without Python (PowerShell).
$ErrorActionPreference = "Stop"
$root = Split-Path $PSScriptRoot -Parent
$out = Join-Path $root "data\Crop_recommendation.csv"

$zones = @{
  coastal_humid    = @("rice","banana","blackgram","maize")
  river_delta      = @("rice","maize","pigeonpeas","blackgram")
  semi_arid_deccan = @("pigeonpeas","maize","chickpea","kidneybeans","lentil","mango")
  western_dry      = @("pomegranate","chickpea","maize","mango")
  northern_plain   = @("chickpea","lentil","maize","kidneybeans","rice")
  northeast_humid  = @("rice","maize","pigeonpeas","kidneybeans")
  tropical_hill    = @("banana","blackgram","maize","rice")
}

$crops = @{
  rice         = @{ N=85;P=42;K=42; t=24.0;h=82.0;ph=6.2;rain=210 }
  maize        = @{ N=90;P=55;K=25; t=23.0;h=65.0;ph=6.0;rain=105 }
  chickpea     = @{ N=46;P=68;K=86; t=20.0;h=68.0;ph=7.1;rain=80 }
  kidneybeans  = @{ N=26;P=58;K=22; t=22.0;h=68.0;ph=6.1;rain=90 }
  pigeonpeas   = @{ N=24;P=76;K=24; t=29.0;h=68.0;ph=6.0;rain=115 }
  blackgram    = @{ N=41;P=79;K=54; t=28.5;h=68.0;ph=7.0;rain=68 }
  lentil       = @{ N=24;P=62;K=24; t=22.0;h=68.0;ph=6.2;rain=52 }
  pomegranate  = @{ N=29;P=50;K=46; t=22.0;h=91.0;ph=6.1;rain=50 }
  banana       = @{ N=108;P=85;K=52; t=28.5;h=76.0;ph=6.1;rain=108 }
  mango        = @{ N=24;P=32;K=38; t=31.0;h=52.0;ph=5.7;rain=45 }
}

$regions = @(
  @{st="Andhra Pradesh";d="Visakhapatnam";lat=17.6868;lon=83.2185;z="coastal_humid"},
  @{st="Andhra Pradesh";d="Kakinada";lat=16.9891;lon=82.2475;z="coastal_humid"},
  @{st="Andhra Pradesh";d="Rajahmundry";lat=17.0005;lon=81.8040;z="river_delta"},
  @{st="Andhra Pradesh";d="Vijayawada";lat=16.5062;lon=80.6480;z="river_delta"},
  @{st="Andhra Pradesh";d="Guntur";lat=16.3067;lon=80.4365;z="river_delta"},
  @{st="Andhra Pradesh";d="Eluru";lat=16.7107;lon=81.0952;z="river_delta"},
  @{st="Andhra Pradesh";d="Nellore";lat=14.4426;lon=79.9865;z="river_delta"},
  @{st="Andhra Pradesh";d="Ongole";lat=15.5057;lon=80.0499;z="river_delta"},
  @{st="Andhra Pradesh";d="Tirupati";lat=13.6288;lon=79.4192;z="semi_arid_deccan"},
  @{st="Andhra Pradesh";d="Anantapur";lat=14.6819;lon=77.6006;z="semi_arid_deccan"},
  @{st="Andhra Pradesh";d="Kadapa";lat=14.4673;lon=78.8242;z="semi_arid_deccan"},
  @{st="Andhra Pradesh";d="Kurnool";lat=15.8281;lon=78.0373;z="semi_arid_deccan"},
  @{st="Telangana";d="Hyderabad";lat=17.3850;lon=78.4867;z="semi_arid_deccan"},
  @{st="Telangana";d="Warangal";lat=17.9689;lon=79.5941;z="semi_arid_deccan"},
  @{st="Karnataka";d="Bengaluru";lat=12.9716;lon=77.5946;z="semi_arid_deccan"},
  @{st="Karnataka";d="Mysuru";lat=12.2958;lon=76.6394;z="tropical_hill"},
  @{st="Tamil Nadu";d="Coimbatore";lat=11.0168;lon=76.9558;z="tropical_hill"},
  @{st="Tamil Nadu";d="Madurai";lat=9.9252;lon=78.1198;z="semi_arid_deccan"},
  @{st="Maharashtra";d="Nashik";lat=19.9975;lon=73.7898;z="western_dry"},
  @{st="Maharashtra";d="Pune";lat=18.5204;lon=73.8567;z="semi_arid_deccan"},
  @{st="Madhya Pradesh";d="Indore";lat=22.7196;lon=75.8577;z="semi_arid_deccan"},
  @{st="Gujarat";d="Ahmedabad";lat=23.0225;lon=72.5714;z="western_dry"},
  @{st="Punjab";d="Ludhiana";lat=30.9010;lon=75.8573;z="northern_plain"},
  @{st="West Bengal";d="Kolkata";lat=22.5726;lon=88.3639;z="northeast_humid"},
  @{st="Odisha";d="Bhubaneswar";lat=20.2961;lon=85.8245;z="northeast_humid"},
  @{st="Assam";d="Guwahati";lat=26.1445;lon=91.7362;z="northeast_humid"},
  @{st="Bihar";d="Patna";lat=25.5941;lon=85.1376;z="northern_plain"},
  @{st="Uttar Pradesh";d="Lucknow";lat=26.8467;lon=80.9462;z="northern_plain"},
  @{st="Rajasthan";d="Jaipur";lat=26.9124;lon=75.7873;z="western_dry"},
  @{st="Kerala";d="Kochi";lat=9.9312;lon=76.2673;z="coastal_humid"}
)

function Rand([double]$lo,[double]$hi) { return $script:r.NextDouble() * ($hi - $lo) + $lo }
$r = [System.Random]::new(42)
$lines = New-Object System.Collections.Generic.List[string]
[void]$lines.Add("latitude,longitude,state,district,N,P,K,temperature,humidity,ph,rainfall,label")

foreach ($reg in $regions) {
  foreach ($crop in $zones[$reg.z]) {
    $b = $crops[$crop]
    for ($i = 0; $i -lt 8; $i++) {
      $N = [math]::Max(0, [int][math]::Round($b.N + (Rand -8 8)))
      $P = [math]::Max(0, [int][math]::Round($b.P + (Rand -6 6)))
      $K = [math]::Max(0, [int][math]::Round($b.K + (Rand -6 6)))
      $t = [math]::Round($b.t + (Rand -2.0 2.0), 2)
      $h = [math]::Round($b.h + (Rand -5.0 5.0), 2)
      $ph = [math]::Round($b.ph + (Rand -0.35 0.35), 2)
      $rain = [math]::Round($b.rain + (Rand -25.0 25.0), 2)
      $lat = [math]::Round($reg.lat + (Rand -0.1 0.1), 5)
      $lon = [math]::Round($reg.lon + (Rand -0.1 0.1), 5)
      $dist = $reg.d -replace ",",""
      [void]$lines.Add("$lat,$lon,$($reg.st),$dist,$N,$P,$K,$t,$h,$ph,$rain,$crop")
    }
  }
}
$utf8NoBom = New-Object System.Text.UTF8Encoding $false
[System.IO.File]::WriteAllLines($out, $lines, $utf8NoBom)
Write-Host "Wrote $($lines.Count - 1) rows to $out"
