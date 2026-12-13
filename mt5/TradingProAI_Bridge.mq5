
#property strict
#property version "0.20"
#property description "TradingProAI MT5 telemetry bridge - no trade execution"

input string InpApiBase = "";
input string InpApiToken = "";
input string InpAccountId = "mt5-account-1";
input string InpBroker = "Switch Markets";
input string InpEnvironment = "demo";
input int InpTimerSeconds = 30;

bool registered = false;

string JsonEscape(string value)
{
   StringReplace(value, "\\", "\\\\");
   StringReplace(value, "\"", "\\\"");
   return value;
}

bool SendPost(string path, string body)
{
   if(InpApiBase == "" || InpApiToken == "")
      return false;

   string url = InpApiBase + path;
   string headers =
      "Content-Type: application/json\r\n"
      "Authorization: Bearer " + InpApiToken + "\r\n";

   char data[];
   char result[];
   string result_headers;

   int count = StringToCharArray(body, data, 0, WHOLE_ARRAY, CP_UTF8);
   if(count <= 1)
      return false;

   ArrayResize(data, count - 1);

   ResetLastError();
   int status = WebRequest(
      "POST", url, headers, 10000,
      data, result, result_headers
   );

   if(status == -1)
   {
      Print("TradingProAI WebRequest error: ", GetLastError());
      return false;
   }

   Print("TradingProAI HTTP status: ", status);
   return (status >= 200 && status < 300);
}

bool RegisterAccount()
{
   string body =
      "{"
      "\"account_id\":\"" + JsonEscape(InpAccountId) + "\","
      "\"broker\":\"" + JsonEscape(InpBroker) + "\","
      "\"login\":\"" + IntegerToString(AccountInfoInteger(ACCOUNT_LOGIN)) + "\","
      "\"server\":\"" + JsonEscape(AccountInfoString(ACCOUNT_SERVER)) + "\","
      "\"platform\":\"MT5\","
      "\"environment\":\"" + JsonEscape(InpEnvironment) + "\","
      "\"symbol\":\"" + JsonEscape(_Symbol) + "\""
      "}";

   return SendPost("/v1/accounts/register", body);
}

void SendHeartbeat()
{
   if(!registered)
   {
      registered = RegisterAccount();
      if(!registered)
         return;
   }

   string body =
      "{"
      "\"account_id\":\"" + JsonEscape(InpAccountId) + "\","
      "\"balance\":" + DoubleToString(AccountInfoDouble(ACCOUNT_BALANCE), 2) + ","
      "\"equity\":" + DoubleToString(AccountInfoDouble(ACCOUNT_EQUITY), 2) + ","
      "\"currency\":\"" + JsonEscape(AccountInfoString(ACCOUNT_CURRENCY)) + "\","
      "\"terminal_connected\":true,"
      "\"symbol\":\"" + JsonEscape(_Symbol) + "\""
      "}";

   SendPost("/v1/mt5/heartbeat", body);
}

int OnInit()
{
   if(InpEnvironment != "demo")
   {
      Print("Only DEMO environment is permitted by this bridge.");
      return INIT_PARAMETERS_INCORRECT;
   }

   if(InpTimerSeconds < 10)
      return INIT_PARAMETERS_INCORRECT;

   EventSetTimer(InpTimerSeconds);
   SendHeartbeat();

   return INIT_SUCCEEDED;
}

void OnTimer()
{
   SendHeartbeat();
}

void OnDeinit(const int reason)
{
   EventKillTimer();
}
