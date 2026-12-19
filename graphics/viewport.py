"""Shared mapping between Windows client pixels and creator coordinates."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Viewport:
    width: int = 1000
    height: int = 800

    @property
    def aspect(self):
        return self.width / self.height

    @property
    def scale(self):
        return min(self.width / 1000, self.height / 800)

    @property
    def padding(self):
        return (self.width / self.scale - 1000) / 2, (self.height / self.scale - 800) / 2

    def menu_point(self, x, y):
        left, top = self.padding
        return x / self.scale - left, y / self.scale - top

    @property
    def pane_offset(self):
        return self.padding[0]/2

    def creator_point(self,x,y,dragging=False):
        u,v=self.menu_point(x,y)
        if dragging or u<524:
            return u+self.pane_offset,v
        return max(524,u-self.pane_offset),v

    @property
    def title_layout(self):
        extra=self.padding[0]
        growth=min(115,extra*.45)
        return -extra+growth*.22,324+growth
