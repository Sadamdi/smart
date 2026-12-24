import 'package:flutter/material.dart';

import '../theme/app_theme.dart';
import 'logo.dart';

/// Bendera negara tujuan. Null berarti semua negara. Program lintas negara memakai ikon bola dunia.
class Bendera extends StatelessWidget {
  const Bendera(this.negara, {super.key, this.lebar = 32});

  final String? negara;
  final double lebar;

  @override
  Widget build(BuildContext context) {
    final tinggi = lebar * 0.7;
    final url = negara == null ? null : urlBendera(negara!);
    final dunia = Icon(
      Icons.public_rounded,
      size: tinggi,
      color: Warna.primary,
    );
    return SizedBox(
      width: lebar,
      height: tinggi,
      child: url == null
          ? dunia
          : ClipRRect(
              borderRadius: BorderRadius.circular(4),
              child: Image.network(
                url,
                fit: BoxFit.cover,
                excludeFromSemantics: true,
                errorBuilder: (_, _, _) => dunia,
              ),
            ),
    );
  }
}
