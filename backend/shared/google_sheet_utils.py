from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build
from decouple import config

credentials_json = eval(config("GOOGLE_CREDENTIALS"))

creds = Credentials.from_service_account_info(credentials_json)
service = build('sheets', 'v4', credentials=creds)


def read_google_sheet(spreadsheet_id: str, range_name: str) -> list:
    """
    Reads data from a Google Sheet and returns it as a list of lists.

    Parameters
    ----------
    spreadsheet_id : str
        The ID of the Google Sheet to read from.
    range_name : str
        The A1 notation of the range to read.

    Returns
    -------
    list
        A list of lists containing the values from the specified range in the Google Sheet.
    """
    values = service.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id,
        range=range_name
    ).execute().get('values', [])
    return values


def write_google_sheet(spreadsheet_id: str, range_name: str, body: dict) -> None:
    """
    Writes data to a Google Sheet.

    Parameters
    ----------
    spreadsheet_id : str
        The ID of the Google Sheet to write to.
    range_name : str
        The A1 notation of the range to write to.
    values : dict
        A dictionnary {"values": List[List]} with the values to write to the specified range in the Google Sheet.

    Returns
    -------
    None
    """
    service.spreadsheets().values().append(
        spreadsheetId=spreadsheet_id,
        range=range_name,
        valueInputOption='USER_ENTERED',
        body=body
    ).execute()
