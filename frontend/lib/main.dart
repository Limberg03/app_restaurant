import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'services/auth_service.dart';

import 'screens/login_screen.dart';
import 'screens/dashboard_screen.dart';
import 'utils/constants.dart';
import 'services/api_service.dart';

void main() {
  runApp(MyApp());
}

class MyApp extends StatelessWidget {
  @override
  Widget build(BuildContext context) {
    return MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => AuthService()),
        ChangeNotifierProvider(create: (_) => ApiService()),
        ],

      child: Consumer<AuthService>(
        builder: (ctx, auth, _) => MaterialApp(
          title: 'Conductor App',
          debugShowCheckedModeBanner: false,
          theme: ThemeData(
            primaryColor: AppConstants.primaryColor,
            scaffoldBackgroundColor: AppConstants.backgroundColor,
            colorScheme: ColorScheme.dark(
              primary: AppConstants.primaryColor,
              secondary: AppConstants.primaryColor,
            ),
          ),
          home: FutureBuilder(
            future: auth.tryAutoLogin(),
            builder: (ctx, authResultSnapshot) =>
                auth.conductor != null ? DashboardScreen() : LoginScreen(),
          ),
          routes: {
            '/login': (ctx) => LoginScreen(),
            '/dashboard': (ctx) => DashboardScreen(),
          },
        ),
      ),
    );
  }
}
