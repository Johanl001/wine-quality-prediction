# test.ps1
Write-Host "Sending test request to Wine Quality Predictor..."

$uri = "http://localhost:8000/predict"
$body = @{
    features = @(10.5,0.51,0.64,2.4,0.107,6,15,0.9973,3.09,0.66,11.8)
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri $uri -Method POST -ContentType "application/json" -Body $body

Write-Host "Response from API:"
$response | ConvertTo-Json -Depth 3
