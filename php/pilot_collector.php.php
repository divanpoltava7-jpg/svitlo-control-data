<?php
// CLI only; reads a synthetic fixture, never writes production data.
if (PHP_SAPI !== 'cli') { http_response_code(403); exit; }
try {
    $raw = stream_get_contents(STDIN, 1048577);
    if ($raw === false || strlen($raw) > 1048576) throw new RuntimeException('Input too large');
    $d = json_decode($raw, true, 64, JSON_THROW_ON_ERROR);
    if (($d['schema_version'] ?? null) !== 1 || ($d['test_only'] ?? null) !== true ||
        ($d['schedule_freshness_verified'] ?? null) !== false ||
        ($d['operator'] ?? null) !== 'poltavaoblenergo' || ($d['group'] ?? null) !== '3.2' ||
        !is_array($d['schedule']['intervals'] ?? null)) throw new RuntimeException('Invalid pilot contract');
    echo json_encode(['success'=>true,'test_only'=>true,'schedule_freshness_verified'=>false,
        'operator'=>$d['operator'],'group'=>$d['group'],'schedule'=>$d['schedule']], JSON_THROW_ON_ERROR), PHP_EOL;
} catch (Throwable $e) { fwrite(STDERR, "Invalid pilot input\n"); exit(1); }
