rule STAR_Training_Marker {
    meta:
        description = "Detects only the invented STAR training marker"
    strings:
        $marker = "STAR_LAB_BENIGN_TRAINING_2026" ascii
    condition:
        $marker
}
