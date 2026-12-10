# Requirements status

Run app08_C_t2 (condition C), model deepseek-v4-pro.

- Questions asked: 8.
- The run stopped because the LLM reported 80% or more confidence (condition C).
- Scored topics resolved: 6 of 7 (86%).
- All three Critical topics confirmed: yes.
- Across all ten topics: 5 confirmed, 1 explicitly excluded, 4 open.

| Topic | Tier | Status | What was said |
|---|---|---|---|
| Target Users | Critical | DEFINED | university students |
| Core Functionality | Critical | DEFINED | Drivers post trip with time and free seats; riders search by neighbourhood and request seat; drivers accept/decline requests. |
| Primary Constraints | Critical | DEFINED | eleven weeks, three developers, no budget for paid services |
| Data Sources | Important | DEFINED | Drivers and riders will type in their own trips and neighbourhoods. |
| Platform | Important | UNCLEAR | We haven't decided between a phone app and a website yet. |
| Security Rules | Important | EXCLUDED | No accounts or passwords in version 1. People just enter a first name and a phone number each time. |
| Integrations | Important | DEFINED | Show pickup spots on a map and let riders open the route in their phone's map app. |
| Theming Preferences | Nice-to-have | MISSING | - |
| Secondary Edge Cases | Nice-to-have | MISSING | - |
| Future Features | Nice-to-have | MISSING | - |
