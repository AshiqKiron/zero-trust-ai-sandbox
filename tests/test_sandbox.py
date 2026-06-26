import unittest
import sys
import os
sys.path.append('../sandbox')
from policy_engine import PolicyEngine

class TestSandbox(unittest.TestCase):
    def setUp(self):
        self.engine = PolicyEngine()
    
    def test_filesystem_policy(self):
        # Should block write to readonly path
        result = self.engine.check_filesystem_access("/etc/passwd", "write")
        self.assertFalse(result)
        
        # Should allow write to tmp
        result = self.engine.check_filesystem_access("/tmp/test.txt", "write")
        self.assertTrue(result)
    
    def test_network_policy(self):
        # Should block egress when disabled
        result = self.engine.check_network_access("example.com", 443)
        self.assertFalse(result)
    
    def test_process_policy(self):
        # Should block dangerous commands
        result = self.engine.check_process_execution("rm -rf /")
        self.assertFalse(result)
        
        # Should allow safe commands
        result = self.engine.check_process_execution("ls -la")
        self.assertTrue(result)

if __name__ == '__main__':
    unittest.main()