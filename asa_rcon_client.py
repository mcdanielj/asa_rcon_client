'''
Ark Survival Ascended RCON Command Line Client
Currently handles the following commands correctly
    ListPlayers -> executed by default if -c "COMMAND" and -b "BROADCAST_MESSAGE" are not present
    Broadcast
    SaveWorld
    DestroyWildDinos
    DoExit
'''
import configparser
import argparse
import re
from connector.RCONClient import RCONClient

def clean_text(raw_string: str, replacement_char=''):
  """Removes all non-alphanumeric and , characters from raw_string

  Args:
      raw_string (str): is a raw string of text
      replacement_char (str, optional): character or string of characters to replace unwanted characters with. Defaults to ''.

  Returns:
      str: Text string with non-alphanumeric text removed Caveat: allows comma (CSV)
  """
  result = re.sub(r'[^0-9a-zA-Z],', replacement_char, raw_string)
  return result

def all_maps(config: configparser.ConfigParser, cmd: str, verbose: bool, timeout: int):
  """Process Commands for All Maps

  Args:
      config (configparser.ConfigParser): Configuration object
      cmd (str): Command string to execute
      verbose (bool): True/False If true shows messages from RCON connector 
      timeout (int): RCON connector timeout value in seconds
  """
  players=False
  destroy=False

  if cmd == 'ListPlayers':
    players = True
  elif cmd == 'DestoryWildDinos':
    verbose=True
    destroy=True
  
  for section in config.sections():
    conn_address=config[section]['addr']
    conn_port=config[section].getint('port')
    conn_admin_pass=config[section]['pass']
    
    try:
      with RCONClient(conn_address, conn_port, conn_admin_pass, verbose, timeout) as rcon:
       response = rcon.command(cmd)
    except Exception as e:
      print(f"An error occurred: {e}")

    if players:
      rsp = response.replace(".", ",")
      players = clean_text(rsp)
      print(players, end="")
    elif destroy:
      print(response)
    else:
      print(response)

def single_map(config: configparser.ConfigParser, map: str, cmd: str, verbose: bool, timeout: int):
  """Process Commands for the defined map

  Args:
      config (configparser.ConfigParser): Configuration object
      map (str): Name of map to connect to
      cmd (str): Command string to execute
      verbose (bool): True/False If true shows messages from RCON connector
      timeout (int): RCON connector timeout value in seconds
  """
  players=False
  destroy=False

  if cmd == 'ListPlayers':
    players = True
  elif cmd == 'DestoryWildDinos':
    verbose=True
    destroy=True
  
  section = map
  conn_address=config[section]['addr']
  conn_port=config[section].getint('port')
  conn_admin_pass=config[section]['pass']

  try:
    with RCONClient(conn_address, conn_port, conn_admin_pass, verbose, timeout) as rcon:
      response = rcon.command(cmd)
  except Exception as e:
    print(f"An error occurred: {e}")
  
  if players:
    rsp = response.replace(".", ",")
    players = clean_text(rsp)
    print(players, end="")
  elif destroy:
    print(response)
  else:
    print(response)

def main():
  """Parses the configuration and sets up commands for execution.

  Raises:
      SystemExit: Conditional exit with error message
  """
  # Parse configuration
  configuration = configparser.ConfigParser()
  configuration.read('config.ini')
  
  parser = argparse.ArgumentParser(prog='rcon_client.py', description='Connects to ASA RCON port to execute commands', epilog='Still testing additional commands.  Will update when they\'re functional.')
  parser.add_argument('--version', action='version', version='%(prog)s 0.1')
  parser.add_argument('-m', '--map', action='store', default='island', choices=['island', 'scorched', 'extinction', 'aberration', 'center', 'astraeos', 'ragnarok', 'all'], required=True, type=str, help='Map name from section in config.ini or "all" to execute on all maps')
  parser.add_argument('-c', '--command', action='store', type=str, default=None, help='Command to execute, multiple words must be enclosed in quotes. Can not be combined with -b')
  parser.add_argument('-b', '--broadcast-message', action='store', type=str, default=None, help='Message to broadcast, multiple words must be enclosed in quotes. Can not be combined with -c')
  parser.add_argument('-t', '--timeout', action='store', default=5, type=int, help='Time in seconds to wait for response.')
  parser.add_argument('-v', '--verbose', action='store_true', help='Turn on/off connector messages. Command output will show.')
  args = parser.parse_args()

  if args.command != None and args.broadcast_message != None:
    print(f'\nCommand and Broadcast are mutually Exclusive. May only use one or the other.\n')
    raise SystemExit(1)
  
  # Assign Arguments
  conn_map=args.map
  if args.broadcast_message != None:
    conn_command="broadcast " + args.broadcast_message
  else:
    conn_command=args.command
  conn_verbosity=args.verbose
  conn_timeout=args.timeout

  if conn_map == 'all':
    all_maps(configuration, conn_command, conn_verbosity, conn_timeout)
  else:
    single_map(configuration, conn_map, conn_command, conn_verbosity, conn_timeout)

if __name__ == '__main__':
  main()